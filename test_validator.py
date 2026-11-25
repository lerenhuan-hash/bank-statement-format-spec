#!/usr/bin/env python3
"""Zero-dependency test suite for validate_statement_export.py."""
from pathlib import Path
import validate_statement_export as v

EX = Path(__file__).resolve().parent / "examples"

def run() -> None:
    for fname, expected_fmt in [
        ("sample_swiss_mt940.sta", "mt940"),
        ("sample_us_quickbooks.qbo", "ofx"),
        ("sample_de_datev_extf.csv", "datev"),
        ("sample_uk_xero.csv", "xero"),
    ]:
        p = EX / fname
        txt = p.read_text(encoding="utf-8")
        assert v.detect_format(p, txt) == expected_fmt
        fn = {"mt940": v.validate_mt940, "ofx": v.validate_ofx_qbo, "datev": v.validate_datev, "xero": v.validate_xero_csv}[expected_fmt]
        ok, errs, info = fn(txt)
        assert ok and not errs, f"{fname} failed: {errs}"
        print(f"[PASS] {fname} -> {info}")

    # 0.01 CHF tamper test MUST fail MT940 reconciliation
    bad_mt = (EX / "sample_swiss_mt940.sta").read_text(encoding="utf-8").replace("14750,50", "14750,51")
    ok_bad, errs_bad, _ = v.validate_mt940(bad_mt)
    assert not ok_bad and any("mismatch" in e.lower() for e in errs_bad)
    print("[PASS] MT940 0.01 CHF tamper detection")

    # Duplicate FITID MUST fail QBO/OFX validation
    bad_qbo = (EX / "sample_us_quickbooks.qbo").read_text(encoding="utf-8").replace("202603100002", "202603020001")
    ok_q, errs_q, _ = v.validate_ofx_qbo(bad_qbo)
    assert not ok_q and any("duplicate" in e.lower() for e in errs_q)
    print("[PASS] QBO/OFX duplicate FITID detection")
    print("ALL 6 VALIDATOR CHECKS PASSED")

if __name__ == "__main__":
    run()
