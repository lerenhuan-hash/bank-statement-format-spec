#!/usr/bin/env python3
"""
Zero-Dependency Global Bank Statement Accounting Export Validator (v1.2.0).
Validates:
- SWIFT MT940 (.sta / .mt940) — Bexio, Abacus, Exact Online, Moneybird (single & multi-statement blocks)
- QuickBooks (.qbo) & Standard OFX (.ofx) — QuickBooks, Wave, MYOB, Sage 50 (FITID, OL-221 XML escaping, 32-char <NAME>, <INTU.BID>)
- German DATEV EXTF (.csv) — DATEV, Lexoffice, sevDesk (comma decimal, positive Umsatz + S/H, TTMM Belegdatum, <=60-char Buchungstext)
- Xero Bank Statement (.csv) — Xero UK/AU/NZ/SG/HK/US (*Date ISO/regional, *Amount, CWE-1236 formula-injection check)
- French Pennylane / FEC Semicolon (.csv)
- Japanese Yayoi (弥生会計) / freee (.csv)

Free Browser-Only Online Validator (zero upload): https://stmtverify.com/tools/accounting-file-validator
Free Browser-Only 40-Code QuickBooks Error Decoder: https://stmtverify.com/tools/qbo-error-code-decoder
Zero-Retention Bank & Wallet PDF Converter: https://stmtverify.com/
License: MIT
"""

from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

_RAW_AMP_RE = re.compile(r"&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);)")
_CTRL_CHAR_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
_FORMULA_INJ_RE = re.compile(r"^[=@]|^[+\-](?![0-9.,\s]+$)")


def _dec(raw: str) -> Decimal:
    cleaned = raw.strip().replace("'", "").replace(" ", "")
    if "," in cleaned and "." not in cleaned:
        cleaned = cleaned.replace(",", ".")
    elif "," in cleaned and "." in cleaned:
        if cleaned.rfind(",") > cleaned.rfind("."):
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
    return Decimal(cleaned)


def validate_mt940(text: str) -> tuple[bool, list[str], dict[str, str]]:
    errors: list[str] = []
    info: dict[str, str] = {}

    if ":20:" not in text:
        errors.append("Missing required SWIFT tag :20: (Transaction Reference Number).")
    if ":25:" not in text:
        errors.append("Missing required SWIFT tag :25: (Account Identification).")

    # Split multi-statement MT940 payloads cleanly on :20: boundaries
    raw_blocks = re.split(r"(?m)(?=^:20:)", text.strip())
    blocks = [b for b in raw_blocks if ":60F:" in b or ":60M:" in b or ":62F:" in b or ":62M:" in b]
    if not blocks:
        blocks = [text]

    total_tx = 0
    info["statement_blocks"] = str(len(blocks))

    for b_idx, blk in enumerate(blocks, start=1):
        prefix = f"Statement #{b_idx}: " if len(blocks) > 1 else ""
        m_open = re.search(r":60[FM]:([CD])(\d{6})([A-Z]{3})([0-9,]+)", blk)
        m_close = re.search(r":62[FM]:([CD])(\d{6})([A-Z]{3})([0-9,]+)", blk)
        if not m_open:
            errors.append(f"{prefix}Missing or malformed :60F:/:60M: opening balance tag.")
        if not m_close:
            errors.append(f"{prefix}Missing or malformed :62F:/:62M: closing balance tag.")

        tx_matches = re.findall(r":61:\d{6}(?:\d{4})?(R?[CD])[A-Z]?([0-9,]+)", blk)
        total_tx += len(tx_matches)

        if m_open and m_close:
            open_sign = Decimal("1") if m_open.group(1) == "C" else Decimal("-1")
            close_sign = Decimal("1") if m_close.group(1) == "C" else Decimal("-1")
            opening = open_sign * _dec(m_open.group(4))
            closing = close_sign * _dec(m_close.group(4))
            currency = m_open.group(3)
            if b_idx == 1:
                info["currency"] = currency
                info["opening_balance"] = f"{opening:.2f}"
            info["closing_balance"] = f"{closing:.2f}"

            delta = Decimal("0.00")
            for dc, amt_raw in tx_matches:
                amt = _dec(amt_raw)
                if dc in ("C", "RD"):
                    delta += amt
                else:
                    delta -= amt
            calculated = opening + delta
            diff = calculated - closing
            info["calculated_closing"] = f"{calculated:.2f}"
            info["discrepancy"] = f"{diff:.2f}"
            if diff != Decimal("0.00"):
                errors.append(
                    f"{prefix}MT940 balance mismatch: Opening ({opening:.2f}) + Net ({delta:.2f}) = {calculated:.2f}, "
                    f"expected Closing ({closing:.2f}) [diff={diff:.2f} {currency}]."
                )

    info["transaction_count"] = str(total_tx)
    return len(errors) == 0, errors, info


def validate_ofx_qbo(text: str, *, require_intu_bid: bool = False) -> tuple[bool, list[str], dict[str, str]]:
    errors: list[str] = []
    info: dict[str, str] = {}

    if "<OFX>" not in text.upper():
        errors.append("Missing <OFX> root block.")
    if _CTRL_CHAR_RE.search(text):
        errors.append("Non-printable ASCII control characters detected (causes QuickBooks OL-221/OL-222 rejection).")

    m_bid = re.search(r"<INTU\.BID>([^\r\n<]+)", text, flags=re.I)
    if m_bid:
        info["intu_bid"] = m_bid.group(1).strip()
    elif require_intu_bid:
        errors.append("Missing <INTU.BID> tag under <SONRS> (causes QuickBooks Desktop OL-301 rejection).")

    blocks = re.findall(r"<STMTTRN>(.*?)</STMTTRN>", text, flags=re.S | re.I)
    if not blocks:
        errors.append("No <STMTTRN> transaction blocks found.")
    info["transaction_count"] = str(len(blocks))

    seen_fitids: set[str] = set()
    dup_fitids: list[str] = []
    total_net = Decimal("0.00")

    for idx, blk in enumerate(blocks, start=1):
        m_amt = re.search(r"<TRNAMT>([^\r\n<]+)", blk, flags=re.I)
        m_dt = re.search(r"<DTPOSTED>(\d{8})", blk, flags=re.I)
        m_fid = re.search(r"<FITID>([^\r\n<]+)", blk, flags=re.I)
        m_name = re.search(r"<NAME>([^\r\n<]+)", blk, flags=re.I)
        m_memo = re.search(r"<MEMO>([^\r\n<]+)", blk, flags=re.I)

        if not m_amt:
            errors.append(f"Row {idx}: missing <TRNAMT>.")
        else:
            try:
                total_net += _dec(m_amt.group(1))
            except InvalidOperation:
                errors.append(f"Row {idx}: invalid numeric <TRNAMT> '{m_amt.group(1).strip()}'.")
        if not m_dt:
            errors.append(f"Row {idx}: missing valid YYYYMMDD <DTPOSTED>.")
        if not m_fid or not m_fid.group(1).strip():
            errors.append(f"Row {idx}: missing <FITID> (required by QuickBooks/Xero deduplication).")
        else:
            fid = m_fid.group(1).strip()
            if fid in seen_fitids:
                dup_fitids.append(fid)
            seen_fitids.add(fid)

        if m_name:
            name_val = m_name.group(1).strip()
            if _RAW_AMP_RE.search(name_val):
                errors.append(
                    f"Row {idx}: unescaped '&' in <NAME> '{name_val}' (triggers QuickBooks OL-221/OL-222; use '&amp;')."
                )
            if len(name_val) > 32:
                errors.append(
                    f"Row {idx}: <NAME> length {len(name_val)} exceeds OFX/QuickBooks 32-character limit ('{name_val[:35]}...')."
                )
        if m_memo:
            memo_val = m_memo.group(1).strip()
            if _RAW_AMP_RE.search(memo_val):
                errors.append(
                    f"Row {idx}: unescaped '&' in <MEMO> '{memo_val[:40]}' (triggers QuickBooks OL-221/OL-222; use '&amp;')."
                )

    if dup_fitids:
        errors.append(f"Duplicate <FITID> detected ({len(dup_fitids)} collisions, e.g. '{dup_fitids[0]}').")

    m_bal = re.search(r"<LEDGERBAL>.*?<BALAMT>([^\r\n<]+)", text, flags=re.S | re.I)
    if m_bal:
        info["ledger_balance"] = m_bal.group(1).strip()
    info["net_transaction_sum"] = f"{total_net:.2f}"

    return len(errors) == 0, errors, info


def validate_datev(text: str) -> tuple[bool, list[str], dict[str, str]]:
    errors: list[str] = []
    info: dict[str, str] = {}
    clean = text.lstrip("\ufeff")
    lines = [ln for ln in clean.splitlines() if ln.strip()]
    if len(lines) < 3:
        return False, ["DATEV EXTF file must contain metadata line, column header line, and >=1 booking row."], info

    if not lines[0].startswith('"EXTF"') and not lines[0].startswith("EXTF"):
        errors.append("Line 1 does not start with EXTF format header.")
    else:
        meta_cols = next(csv.reader(io.StringIO(lines[0]), delimiter=";"), [])
        if len(meta_cols) >= 16:
            wj = meta_cols[12].strip()
            d_from = meta_cols[14].strip()
            d_to = meta_cols[15].strip()
            if re.match(r"^\d{8}$", wj) and re.match(r"^\d{8}$", d_from) and re.match(r"^\d{8}$", d_to):
                wj_end = f"{int(wj[:4]) + 1}{wj[4:]}"
                if d_from < wj or d_to >= wj_end:
                    errors.append(
                        f"DATEV EXTF Line 1 fiscal-year mismatch: WJ-Beginn={wj} cannot cover Datum von={d_from}..Datum bis={d_to} "
                        "(causes DATEV #EXC import rejection; split by fiscal year)."
                    )

    reader = list(csv.reader(io.StringIO("\n".join(lines[1:])), delimiter=";"))
    headers = reader[0]
    rows = reader[1:]
    info["row_count"] = str(len(rows))
    if len(headers) < 6 or "Umsatz" not in headers[0]:
        errors.append(f"Unexpected DATEV header row (col 0='{headers[0] if headers else ''}').")

    col_belegdatum = next((i for i, h in enumerate(headers) if "belegdatum" in h.lower()), -1)
    col_buchungstext = next((i for i, h in enumerate(headers) if "buchungstext" in h.lower()), -1)

    for idx, row in enumerate(rows, start=1):
        if len(row) < 2:
            errors.append(f"Booking row {idx}: fewer than 2 semicolon-separated columns.")
            continue
        amt_raw = row[0].strip()
        sh_raw = row[1].strip().upper()
        if "." in amt_raw and "," not in amt_raw:
            errors.append(f"Booking row {idx}: uses dot decimal '{amt_raw}' instead of German comma decimal.")
        try:
            amt_val = _dec(amt_raw)
            if amt_val < Decimal("0"):
                errors.append(
                    f"Booking row {idx}: negative Umsatz '{amt_raw}' violates DATEV EXTF spec (must be positive with S/H indicator)."
                )
        except InvalidOperation:
            errors.append(f"Booking row {idx}: invalid amount '{amt_raw}'.")
        if sh_raw not in ("S", "H"):
            errors.append(f"Booking row {idx}: Soll/Haben indicator must be 'S' or 'H', got '{sh_raw}'.")

        if col_belegdatum >= 0 and col_belegdatum < len(row):
            bd = row[col_belegdatum].strip()
            if bd and not re.match(r"^\d{3,4}$", bd):
                errors.append(f"Booking row {idx}: Belegdatum '{bd}' must be 4-digit TTMM format (e.g. '1503').")
            elif bd:
                dd_int = int(bd[:-2])
                mm_int = int(bd[-2:])
                if not (1 <= dd_int <= 31 and 1 <= mm_int <= 12):
                    errors.append(f"Booking row {idx}: Belegdatum '{bd}' has invalid day/month (expected TTMM).")

        if col_buchungstext >= 0 and col_buchungstext < len(row):
            bt = row[col_buchungstext].strip()
            if len(bt) > 60:
                errors.append(f"Booking row {idx}: Buchungstext length {len(bt)} exceeds DATEV 60-character limit.")

    return len(errors) == 0, errors, info


def validate_xero_csv(text: str) -> tuple[bool, list[str], dict[str, str]]:
    errors: list[str] = []
    info: dict[str, str] = {}
    clean = text.lstrip("\ufeff")
    rows = list(csv.DictReader(io.StringIO(clean)))
    if not rows:
        return False, ["Xero CSV contains no transaction rows."], info

    fieldnames = list(rows[0].keys())
    for req in ("*Date", "*Amount"):
        if req not in fieldnames:
            errors.append(f"Missing required Xero header column '{req}'. Found: {fieldnames}")

    info["row_count"] = str(len(rows))
    total = Decimal("0.00")
    for idx, r in enumerate(rows, start=1):
        dt = (r.get("*Date") or "").strip()
        amt_s = (r.get("*Amount") or "").strip()
        if not dt:
            errors.append(f"Row {idx}: empty *Date.")
        elif not re.match(r"^(\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{2,4}|\d{1,2}\s+[A-Za-z]{3}\s+\d{4})$", dt):
            errors.append(f"Row {idx}: unrecognized *Date format '{dt}' (prefer unambiguous ISO YYYY-MM-DD).")
        try:
            total += _dec(amt_s)
        except InvalidOperation:
            errors.append(f"Row {idx}: invalid *Amount '{amt_s}'.")
        for col_name, cell_val in r.items():
            if col_name == "*Amount" or not cell_val:
                continue
            if _FORMULA_INJ_RE.match(cell_val.strip()):
                errors.append(
                    f"Row {idx} column '{col_name}': potential CSV formula injection (CWE-1236) starting with '{cell_val.strip()[:12]}'."
                )
    info["net_amount"] = f"{total:.2f}"

    return len(errors) == 0, errors, info


def validate_french_fec_csv(text: str) -> tuple[bool, list[str], dict[str, str]]:
    errors: list[str] = []
    info: dict[str, str] = {}
    clean = text.lstrip("\ufeff")
    rows = list(csv.DictReader(io.StringIO(clean), delimiter=";"))
    if not rows:
        return False, ["French FEC / Pennylane CSV contains no transaction rows."], info
    fieldnames = list(rows[0].keys())
    if len(fieldnames) < 4:
        errors.append(f"Expected semicolon-separated French accounting columns, found {fieldnames}")
    info["row_count"] = str(len(rows))
    net_total = Decimal("0.00")
    for idx, r in enumerate(rows, start=1):
        dt = (r.get("Date") or "").strip()
        if not dt:
            errors.append(f"Row {idx}: empty Date.")
        amt_raw = (r.get("Montant_Net") or r.get("Credit") or r.get("Debit") or "").strip()
        if "." in amt_raw and "," not in amt_raw:
            errors.append(f"Row {idx}: uses dot decimal '{amt_raw}' instead of French comma decimal.")
        try:
            if amt_raw:
                net_total += _dec(amt_raw)
        except InvalidOperation:
            errors.append(f"Row {idx}: invalid amount '{amt_raw}'.")
    info["net_amount"] = f"{net_total:.2f}"
    return len(errors) == 0, errors, info


def validate_yayoi_csv(text: str) -> tuple[bool, list[str], dict[str, str]]:
    errors: list[str] = []
    info: dict[str, str] = {}
    clean = text.lstrip("\ufeff")
    if re.search(r"[０-９]", clean):
        errors.append("Full-width numerals (０-９) detected; normalize to half-width ASCII digits before Yayoi/freee import.")
    rows = list(csv.DictReader(io.StringIO(clean)))
    if not rows:
        return False, ["Yayoi / freee CSV contains no transaction rows."], info
    fieldnames = list(rows[0].keys())
    if "取引日" not in fieldnames:
        errors.append(f"Missing Japanese date header '取引日'. Found: {fieldnames}")
    info["row_count"] = str(len(rows))
    for idx, r in enumerate(rows, start=1):
        dt = (r.get("取引日") or "").strip()
        if not re.match(r"^\d{4}/\d{2}/\d{2}$", dt):
            errors.append(f"Row {idx}: expected YYYY/MM/DD date, got '{dt}'.")
        for col in ("お預り金額(入金)", "お支払金額(出金)"):
            val = (r.get(col) or "").strip()
            if val:
                try:
                    _dec(val)
                except InvalidOperation:
                    errors.append(f"Row {idx}: invalid amount '{val}' in '{col}'.")
    return len(errors) == 0, errors, info


def detect_format(path: Path, text: str) -> str:
    ext = path.suffix.lower()
    if ext in (".sta", ".mt940") or ":60F:" in text or ":62F:" in text:
        return "mt940"
    if ext in (".qbo", ".ofx") or "<OFX>" in text.upper():
        return "ofx"
    clean = text.lstrip("\ufeff")
    first_line = clean.splitlines()[0] if clean.splitlines() else ""
    if first_line.startswith('"EXTF"') or first_line.startswith("EXTF;"):
        return "datev"
    if "*Date" in first_line and "*Amount" in first_line:
        return "xero"
    if "取引日" in first_line or "お預り金額" in first_line:
        return "yayoi"
    if ";" in first_line and ("Libelle" in first_line or "Montant_Net" in first_line):
        return "fec"
    raise ValueError("Unable to auto-detect accounting format. Pass --format mt940|ofx|datev|xero|fec|yayoi.")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate MT940, QBO/OFX, DATEV EXTF, Xero, French FEC, and Japanese Yayoi exports."
    )
    parser.add_argument("file", type=Path, help="Path to exported accounting file")
    parser.add_argument(
        "--format",
        choices=["auto", "mt940", "ofx", "datev", "xero", "fec", "yayoi"],
        default="auto",
    )
    args = parser.parse_args()

    if not args.file.exists():
        print(f"[ERROR] File not found: {args.file}", file=sys.stderr)
        return 2

    raw_bytes = args.file.read_bytes()
    text = ""
    for enc in ("utf-8-sig", "cp932", "cp1252"):
        try:
            cand = raw_bytes.decode(enc)
            if enc == "cp932" and ("EXTF" in cand[:16] or not re.search(r"[\u3040-\u9fff]", cand)):
                continue
            text = cand
            break
        except UnicodeDecodeError:
            continue
    if not text:
        text = raw_bytes.decode("utf-8", errors="replace")
    fmt = detect_format(args.file, text) if args.format == "auto" else args.format
    if fmt == "ofx":
        ok, errors, info = validate_ofx_qbo(text, require_intu_bid=(args.file.suffix.lower() == ".qbo"))
    else:
        validators = {
            "mt940": validate_mt940,
            "datev": validate_datev,
            "xero": validate_xero_csv,
            "fec": validate_french_fec_csv,
            "yayoi": validate_yayoi_csv,
        }
        ok, errors, info = validators[fmt](text)
    print(f"Format: {fmt.upper()} | File: {args.file.name} | Status: {'PASS' if ok else 'FAIL'}")
    for k, v in info.items():
        print(f"  {k}: {v}")
    for err in errors:
        print(f"  [!] {err}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
