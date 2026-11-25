#!/usr/bin/env python3
"""
Zero-Dependency Global Bank Statement Accounting Export Validator.
Validates SWIFT MT940 (.sta), QuickBooks (.qbo) / OFX (.ofx), German DATEV EXTF (.csv),
and Xero Bank Statement (.csv) files before importing into accounting software.

Project home & reference: https://stmtverify.com/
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

    m_open = re.search(r":60[FM]:([CD])(\d{6})([A-Z]{3})([0-9,]+)", text)
    m_close = re.search(r":62[FM]:([CD])(\d{6})([A-Z]{3})([0-9,]+)", text)
    if not m_open:
        errors.append("Missing or malformed :60F:/:60M: opening balance tag.")
    if not m_close:
        errors.append("Missing or malformed :62F:/:62M: closing balance tag.")

    tx_matches = re.findall(r":61:\d{6}(?:\d{4})?(R?[CD])([0-9,]+)", text)
    info["transaction_count"] = str(len(tx_matches))

    if m_open and m_close:
        open_sign = Decimal("1") if m_open.group(1) == "C" else Decimal("-1")
        close_sign = Decimal("1") if m_close.group(1) == "C" else Decimal("-1")
        opening = open_sign * _dec(m_open.group(4))
        closing = close_sign * _dec(m_close.group(4))
        currency = m_open.group(3)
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
                f"MT940 balance mismatch: Opening ({opening:.2f}) + Net ({delta:.2f}) = {calculated:.2f}, "
                f"expected Closing ({closing:.2f}) [diff={diff:.2f} {currency}]."
            )

    return len(errors) == 0, errors, info


def validate_ofx_qbo(text: str) -> tuple[bool, list[str], dict[str, str]]:
    errors: list[str] = []
    info: dict[str, str] = {}

    if "<OFX>" not in text.upper():
        errors.append("Missing <OFX> root block.")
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

    reader = list(csv.reader(io.StringIO("\n".join(lines[1:])), delimiter=";"))
    headers = reader[0]
    rows = reader[1:]
    info["row_count"] = str(len(rows))
    if len(headers) < 6 or "Umsatz" not in headers[0]:
        errors.append(f"Unexpected DATEV header row (col 0='{headers[0] if headers else ''}').")

    for idx, row in enumerate(rows, start=1):
        if len(row) < 2:
            errors.append(f"Booking row {idx}: fewer than 2 semicolon-separated columns.")
            continue
        amt_raw = row[0].strip()
        sh_raw = row[1].strip().upper()
        if "." in amt_raw and "," not in amt_raw:
            errors.append(f"Booking row {idx}: uses dot decimal '{amt_raw}' instead of German comma decimal.")
        try:
            _dec(amt_raw)
        except InvalidOperation:
            errors.append(f"Booking row {idx}: invalid amount '{amt_raw}'.")
        if sh_raw not in ("S", "H"):
            errors.append(f"Booking row {idx}: Soll/Haben indicator must be 'S' or 'H', got '{sh_raw}'.")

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
        try:
            total += _dec(amt_s)
        except InvalidOperation:
            errors.append(f"Row {idx}: invalid *Amount '{amt_s}'.")
    info["net_amount"] = f"{total:.2f}"

    return len(errors) == 0, errors, info


def detect_format(path: Path, text: str) -> str:
    ext = path.suffix.lower()
    if ext in (".sta", ".mt940") or ":60F:" in text or ":62F:" in text:
        return "mt940"
    if ext in (".qbo", ".ofx") or "<OFX>" in text.upper():
        return "ofx"
    clean = text.lstrip("\ufeff")
    if clean.startswith('"EXTF"') or clean.startswith("EXTF;"):
        return "datev"
    if "*Date" in clean.splitlines()[0] and "*Amount" in clean.splitlines()[0]:
        return "xero"
    raise ValueError("Unable to auto-detect accounting format. Pass --format mt940|ofx|datev|xero.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate MT940, QBO/OFX, DATEV EXTF, and Xero CSV exports.")
    parser.add_argument("file", type=Path, help="Path to exported accounting file")
    parser.add_argument("--format", choices=["auto", "mt940", "ofx", "datev", "xero"], default="auto")
    args = parser.parse_args()

    if not args.file.exists():
        print(f"[ERROR] File not found: {args.file}", file=sys.stderr)
        return 2

    text = args.file.read_text(encoding="utf-8", errors="replace")
    fmt = detect_format(args.file, text) if args.format == "auto" else args.format
    validators = {
        "mt940": validate_mt940,
        "ofx": validate_ofx_qbo,
        "datev": validate_datev,
        "xero": validate_xero_csv,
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
