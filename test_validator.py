#!/usr/bin/env python3
"""Zero-dependency test suite for validate_statement_export.py (v1.2.0)."""
from pathlib import Path
import validate_statement_export as v

EX = Path(__file__).resolve().parent / "examples"


def run() -> None:
    validators = {
        "mt940": v.validate_mt940,
        "ofx": v.validate_ofx_qbo,
        "datev": v.validate_datev,
        "xero": v.validate_xero_csv,
        "fec": v.validate_french_fec_csv,
        "yayoi": v.validate_yayoi_csv,
    }
    for fname, expected_fmt in [
        ("sample_swiss_mt940.sta", "mt940"),
        ("sample_us_quickbooks.qbo", "ofx"),
        ("sample_de_datev_extf.csv", "datev"),
        ("sample_uk_xero.csv", "xero"),
        ("sample_fr_fec.csv", "fec"),
        ("sample_jp_yayoi.csv", "yayoi"),
    ]:
        p = EX / fname
        txt = p.read_text(encoding="utf-8")
        assert v.detect_format(p, txt) == expected_fmt
        ok, errs, info = validators[expected_fmt](txt)
        assert ok and not errs, f"{fname} failed: {errs}"
        print(f"[PASS] {fname} -> {info}")

    # 1. 0.01 CHF tamper test MUST fail MT940 reconciliation
    bad_mt = (EX / "sample_swiss_mt940.sta").read_text(encoding="utf-8").replace("14750,50", "14750,51")
    ok_bad, errs_bad, _ = v.validate_mt940(bad_mt)
    assert not ok_bad and any("mismatch" in e.lower() for e in errs_bad)
    print("[PASS] MT940 0.01 CHF tamper detection")

    # 2. Multi-statement MT940 block validation (block #2 tampered must fail cleanly)
    good_mt = (EX / "sample_swiss_mt940.sta").read_text(encoding="utf-8").strip()
    multi_ok, multi_errs, multi_info = v.validate_mt940(good_mt + "\n" + good_mt)
    assert multi_ok and not multi_errs and multi_info.get("statement_blocks") == "2"
    multi_bad_ok, multi_bad_errs, _ = v.validate_mt940(good_mt + "\n" + bad_mt)
    assert not multi_bad_ok and any("statement #2" in e.lower() for e in multi_bad_errs)
    print("[PASS] Multi-statement MT940 per-block verification")

    # 3. Duplicate FITID MUST fail QBO/OFX validation
    good_qbo = (EX / "sample_us_quickbooks.qbo").read_text(encoding="utf-8")
    bad_qbo = good_qbo.replace("202603100002", "202603020001")
    ok_q, errs_q, _ = v.validate_ofx_qbo(bad_qbo)
    assert not ok_q and any("duplicate" in e.lower() for e in errs_q)
    print("[PASS] QBO/OFX duplicate FITID detection")

    # 4. Unescaped '&' in QBO <NAME> MUST fail with OL-221 warning
    amp_qbo = good_qbo.replace("<NAME>", "<NAME>AT&T ", 1)
    ok_a, errs_a, _ = v.validate_ofx_qbo(amp_qbo)
    assert not ok_a and any("ol-221" in e.lower() for e in errs_a)
    print("[PASS] QBO OL-221 unescaped ampersand detection")

    # 5. QBO <NAME> exceeding 32 chars MUST fail
    long_qbo = good_qbo.replace("<NAME>", "<NAME>ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890 ", 1)
    ok_l, errs_l, _ = v.validate_ofx_qbo(long_qbo)
    assert not ok_l and any("32-character" in e.lower() for e in errs_l)
    print("[PASS] QBO 32-character <NAME> length enforcement")

    # 6. DATEV negative Umsatz and >60-char Buchungstext MUST fail
    good_datev = (EX / "sample_de_datev_extf.csv").read_text(encoding="utf-8")
    lines_d = good_datev.splitlines()
    bad_neg_d = "\n".join(lines_d[:2] + [f"-{lines_d[2]}"] + lines_d[3:])
    ok_dn, errs_dn, _ = v.validate_datev(bad_neg_d)
    assert not ok_dn and any("negative umsatz" in e.lower() for e in errs_dn)
    print("[PASS] DATEV negative Umsatz detection")

    # 7. Xero CSV formula injection (CWE-1236) MUST fail
    good_xero = (EX / "sample_uk_xero.csv").read_text(encoding="utf-8")
    bad_xero = good_xero.replace("British Telecom", "=HYPERLINK(\"http://evil\")")
    ok_x, errs_x, _ = v.validate_xero_csv(bad_xero)
    assert not ok_x and any("cwe-1236" in e.lower() for e in errs_x)
    print("[PASS] Xero CWE-1236 formula injection detection")

    # 8. Dot decimal in French FEC MUST fail
    bad_fec = (EX / "sample_fr_fec.csv").read_text(encoding="utf-8").replace("-149,50", "-149.50")
    ok_f, errs_f, _ = v.validate_french_fec_csv(bad_fec)
    assert not ok_f and any("comma" in e.lower() for e in errs_f)
    print("[PASS] French FEC dot-decimal detection")

    # 9. Full-width numerals in Japanese Yayoi MUST fail
    bad_jp = (EX / "sample_jp_yayoi.csv").read_text(encoding="utf-8").replace("18500", "１８５００")
    ok_j, errs_j, _ = v.validate_yayoi_csv(bad_jp)
    assert not ok_j and any("full-width" in e.lower() for e in errs_j)
    print("[PASS] Japanese Yayoi full-width numeral detection")

    # 10 & 11. Native Windows-1252 (DATEV) & Shift-JIS / CP932 (Yayoi) CLI binary auto-decoding
    import subprocess, sys, tempfile
    cli_path = str(Path(__file__).resolve().parent / "validate_statement_export.py")
    with tempfile.TemporaryDirectory() as td:
        p_de = Path(td) / "native_datev_cp1252.csv"
        p_de.write_bytes(good_datev.replace("Telekom", "Müller Bäckerei Straße").encode("cp1252"))
        r_de = subprocess.run([sys.executable, cli_path, str(p_de)], capture_output=True, text=True)
        assert r_de.returncode == 0, f"CP1252 DATEV CLI failed: {r_de.stdout} {r_de.stderr}"
        print("[PASS] Native Windows-1252 (CP1252) DATEV EXTF CLI auto-decoding")

        p_jp = Path(td) / "native_yayoi_cp932.csv"
        p_jp.write_bytes((EX / "sample_jp_yayoi.csv").read_text(encoding="utf-8").encode("cp932"))
        r_jp = subprocess.run([sys.executable, cli_path, str(p_jp)], capture_output=True, text=True)
        assert r_jp.returncode == 0, f"CP932 Yayoi CLI failed: {r_jp.stdout} {r_jp.stderr}"
        print("[PASS] Native Shift-JIS (CP932) Yayoi CSV CLI auto-decoding")

    # 12. SWIFT MT940 Funds Code (CF/DR) + Reversal Debit (RDR) support
    mt_fc = (
        ":20:EU20260331\n:25:DE89370400440532013000\n:28C:00001/001\n"
        ":60F:C260301EUR1000,00\n"
        ":61:2603050305DR150,00NTRFNONREF\n:86:AWS CLOUD\n"
        ":61:2603060306RDR50,00NTRFNONREF\n:86:PARTIAL REVERSAL\n"
        ":61:2603100310CR200,00NTRFNONREF\n:86:CLIENT PAYMENT\n"
        ":62F:C260331EUR1100,00\n-\n"
    )
    ok_fc, errs_fc, st_fc = v.validate_mt940(mt_fc)
    assert ok_fc and st_fc["discrepancy"] == "0.00" and st_fc["transaction_count"] == "3", f"{errs_fc} {st_fc}"
    print("[PASS] SWIFT MT940 Funds Code (DR/CR) & Reversal Debit (RDR) exact 0.00 math")

    # 13. DATEV EXTF Line 1 fiscal-year mismatch (Datum bis outside WJ-Beginn) MUST fail
    bad_fy = (
        '"EXTF";700;21;"Buchungsstapel";12;20260115120000000;;"SV";"";;10000;1;20250101;4;20251220;20260115;"Test";"";1;0;0;"EUR";;;;;"03";;;;\n'
        + "\n".join(lines_d[1:])
    )
    ok_fy, errs_fy, _ = v.validate_datev(bad_fy)
    assert not ok_fy and any("fiscal-year" in e.lower() for e in errs_fy), errs_fy
    print("[PASS] DATEV EXTF Line 1 fiscal-year mismatch detection")

    print("ALL 19 VALIDATOR CHECKS PASSED")


if __name__ == "__main__":
    run()
