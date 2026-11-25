# Global Bank Statement Accounting Format Reference & CLI Validator

A clean, zero-dependency Python CLI validator and field-level technical specification covering the **8 trickiest accounting software import formats** across 12 tax regions:

- **QuickBooks Web Connect (`.qbo`) & Standard `.ofx`** (US / Canada / Australia MYOB & Xero)
- **SWIFT MT940 (`.sta` / `.mt940`)** (Switzerland Bexio / Abacus, Netherlands Exact Online / Moneybird, EU)
- **German DATEV EXTF (`.csv`)** (SKR03, German comma decimals, `S`/`H` debit-credit flags)
- **Xero Bank Statement CSV (`.csv`)** (`*Date`, `*Amount`, `DD/MM/YYYY` UK/AU/SG/HK validation)

> **Need to convert bank or credit card PDFs / scans directly into these formats without writing parsers?**
> Try the zero-retention, no-account online converter at **[StatementVerified (stmtverify.com)](https://stmtverify.com/)** — processes PDFs strictly in volatile RAM with cent-exact `Opening + Credits − Debits = Closing` verification.

---

## Why Bank Statement Imports Fail in Accounting Software (Quick Reference)

| Region & Software | Target Format | #1 Import Failure Pitfall | Required Rule |
| :--- | :--- | :--- | :--- |
| **US — QuickBooks Online / Desktop** | `.qbo` (Web Connect) | Duplicate transaction collisions or rejected signs | Unique `<FITID>` per transaction; exact `<BALAMT>` & `<TRNAMT>` decimal precision |
| **Canada / AU / NZ — Wave, Sage 50, MYOB** | `.ofx` | Date column ambiguity (`MM/DD` vs `DD/MM`) | ISO-style `YYYYMMDD` `<DTPOSTED>` timestamps inside `<STMTTRN>` |
| **UK / SG / HK — Xero & FreeAgent** | Xero `.csv` | Missing asterisk headers or US date swaps | Exact `*Date` (`DD/MM/YYYY`), `*Amount` (signed decimal), `Payee`, `Description` |
| **Germany / Austria — DATEV & Lexoffice** | `DATEV EXTF .csv` | Period decimals broken in German Excel/DATEV | Semicolon `;` delimiter, comma decimals (`4820,50`), explicit `S`/`H` column, SKR03 accounts |
| **Switzerland — Bexio, Abacus & Crésus** | `SWIFT MT940 (.sta)` | Apostrophe thousands (`CHF 12'450.50`) parsed as text | Strip apostrophes into comma-decimal MT940 `:60F:` / `:61:` / `:62F:` balance tags |
| **Netherlands — Exact Online & Moneybird** | `SWIFT MT940 (.sta)` | `Af` / `Bij` unsigned columns inverted | Strict `D` (Debit / Af) vs `C` (Credit / Bij) indicators with `:60F:` → `:62F:` cent proof |
| **France — Pennylane, Indy & FEC** | Semicolon `.csv` | Broken accents & decimal commas in Excel FR | UTF-8 BOM encoding, `;` separator, `JJ/MM/AAAA`, comma decimal amounts |
| **Japan — 弥生会計 (Yayoi) & freee** | Accounting `.csv` | Full-width numerals (`１２，４５０`) & Wareki dates | Normalized half-width ASCII integers (`¥`), `YYYY/MM/DD`, UTF-8 BOM / Shift-JIS safe |

---

## Zero-Dependency CLI Validator (`validate_statement_export.py`)

Requires **Python 3.9+** (standard library only — `pip install` not needed).

### Usage

```bash
# Auto-detect format (.sta/.mt940, .qbo/.ofx, DATEV EXTF .csv, or Xero .csv)
python validate_statement_export.py path/to/export.sta

# Explicitly specify format
python validate_statement_export.py --format mt940 statement.sta
python validate_statement_export.py --format ofx bank_import.qbo
python validate_statement_export.py --format datev EXTF_Buchungsstapel.csv
python validate_statement_export.py --format xero Xero_BankImport.csv
```

### What It Checks

1. **MT940 (`.sta` / `.mt940`)**:
   - Required SWIFT tags (`:20:`, `:25:`, `:60F:`, `:62F:`)
   - Exact `Decimal` balance reconciliation: `Opening (:60F:) + Credits (:61: C) − Debits (:61: D) == Closing (:62F:)`
2. **OFX / QuickBooks `.qbo`**:
   - Required `<OFX>`, `<STMTTRN>`, `<TRNAMT>`, `<DTPOSTED>`, `<FITID>` blocks
   - Duplicate `<FITID>` detection (the #1 cause of silently skipped rows in QuickBooks)
   - Numeric parse validation across all `<TRNAMT>` entries
3. **DATEV EXTF (`.csv`)**:
   - Valid `EXTF` metadata header line & semicolon `;` column structure
   - German comma-decimal syntax & valid `S` / `H` (Soll / Haben) markers on every booking row
4. **Xero Bank CSV (`.csv`)**:
   - Mandatory `*Date` and `*Amount` headers
   - Strict numeric parsing on every `*Amount` cell and non-empty date verification

---

## Direct Regional PDF-to-Accounting Guides

If you start from raw bank PDFs, encrypted statements, or paper scans instead of structured exports:

- **US (Chase, BofA, Wells Fargo, Amex → QuickBooks `.QBO`)**: https://stmtverify.com/
- **UK (Barclays, HSBC, Lloyds, Monzo → Xero CSV)**: https://stmtverify.com/lp/uk-xero-bank-pdf
- **Germany (Sparkasse, Volksbank, Commerzbank → DATEV EXTF)**: https://stmtverify.com/lp/sparkasse-pdf-in-datev
- **Switzerland (UBS, PostFinance, Raiffeisen CHF → Bexio MT940 `.sta`)**: https://stmtverify.com/lp/swiss-bexio-mt940-pdf
- **Netherlands (ING, Rabobank, ABN AMRO → Exact Online MT940)**: https://stmtverify.com/lp/nl-mt940-exact-bank-pdf
- **France (Crédit Agricole, BNP, Société Générale → Pennylane / FEC)**: https://stmtverify.com/lp/credit-agricole-pdf-excel
- **Japan (三菱UFJ, 三井住友, 楽天銀行 → 弥生会計 / freee CSV)**: https://stmtverify.com/lp/yayoi-bank-pdf-csv
- **Singapore & Hong Kong (HSBC HK, DBS, OCBC → Audit Excel & Xero)**: https://stmtverify.com/lp/sg-hk-audit-bank-pdf
- **Full 66-Bank Directory**: https://stmtverify.com/directory

## License

MIT License — free for personal, bookkeeping firm, and commercial integration use.
