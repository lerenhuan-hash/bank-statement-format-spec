#!/usr/bin/env python3
"""Zero-dependency test suite for validate_statement_export.py (v1.1.0)."""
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

    # 2. Duplicate FITID MUST fail QBO/OFX validation
    bad_qbo = (EX / "sample_us_quickbooks.qbo").read_text(encoding="utf-8").replace("202603100002", "202603020001")
    ok_q, errs_q, _ = v.validate_ofx_qbo(bad_qbo)
    assert not ok_q and any("duplicate" in e.lower() for e in errs_q)
    print("[PASS] QBO/OFX duplicate FITID detection")

    # 3. Dot decimal in French FEC MUST fail
    bad_fec = (EX / "sample_fr_fec.csv").read_text(encoding="utf-8").replace("-149,50", "-149.50")
    ok_f, errs_f, _ = v.validate_french_fec_csv(bad_fec)
    assert not ok_f and any("comma" in e.lower() for e in errs_f)
    print("[PASS] French FEC dot-decimal detection")

    # 4. Full-width numerals in Japanese Yayoi MUST fail
    bad_jp = (EX / "sample_jp_yayoi.csv").read_text(encoding="utf-8").replace("18500", "１８５００")
    ok_j, errs_j, _ = v.validate_yayoi_csv(bad_jp)
    assert not ok_j and any("full-width" in e.lower() for e in errs_j)
    print("[PASS] Japanese Yayoi full-width numeral detection")

    print("ALL 10 VALIDATOR CHECKS PASSED")


if __name__ == "__main__":
    run()
