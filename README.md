# Global Bank Statement Accounting Format Reference & CLI Validator

[![Validator CI](https://github.com/lerenhuan-hash/bank-statement-format-spec/actions/workflows/ci.yml/badge.svg)](https://github.com/lerenhuan-hash/bank-statement-format-spec/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/bank-statement-spec.svg)](https://pypi.org/project/bank-statement-spec/)
[![npm](https://img.shields.io/npm/v/bank-statement-spec.svg)](https://www.npmjs.com/package/bank-statement-spec)
[![StmtVerify Bank Statement Auditor](https://img.shields.io/badge/StmtVerify%20Bank%20Statement%20Auditor-Google%20Sheets-4285F4.svg)](https://stmtverify.com/tools/google-sheets-bank-statement-addon)
[![Chrome Web Store](https://img.shields.io/badge/Chrome%20Web%20Store-v1.2.1%20Live-34A853.svg)](https://chromewebstore.google.com/detail/obfkjcgbdlndficoikgpkacmkkjfhbfj)
[![Firefox Add-on](https://img.shields.io/badge/Firefox%20AMO-v1.2.1%20Live-FF7139.svg)](https://addons.mozilla.org/en-US/firefox/addon/stmtverify-bank-pdf-excel/)
[![Edge Add-on](https://img.shields.io/badge/Edge%20Add--ons-v1.2.1%20Live-0078D7.svg)](https://microsoftedge.microsoft.com/addons/detail/cmdoabhidiglpnopledmfkhlbonndhim)
[![Glama MCP Connector](https://glama.ai/mcp/connectors/io.github.lerenhuan-hash/stmtverify/badges/score.svg)](https://glama.ai/mcp/connectors/io.github.lerenhuan-hash/stmtverify)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)

A clean, zero-dependency Python CLI validator and field-level technical specification covering the **trickiest global accounting software import formats** across 12 tax regions — plus cross-border digital wallet reconciliation specs (PayPal, Revolut, Payoneer):

- **QuickBooks Web Connect (`.qbo`) & Standard `.ofx` / `.qfx` (v1 SGML & v2 XML)** (US / Canada / Australia MYOB & Xero)
- **ISO 20022 `camt.053` XML (`.xml`)** (SEPA / European & global bank-to-customer statement XML with `OPBD`/`PRCD`/`CLBD` exact cent proof and XXE protection)
- **SWIFT MT940 (`.sta` / `.mt940`)** (Switzerland Bexio / Abacus, Netherlands Exact Online / Moneybird, Belgium, EU)
- **German DATEV EXTF (`.csv`)** (SKR03, German comma decimals, `S`/`H` Soll/Haben flags)
- **Xero Bank Statement CSV (`.csv`)** (`*Date` ISO `YYYY-MM-DD` / regional, `*Amount`, spreadsheet formula-injection safety check)
- **French Pennylane / Indy / PCG Semicolon CSV (`.csv`)** (UTF-8 BOM, `;` delimiter, comma decimals — bank-statement import CSV, distinct from statutory 18-column DGFiP annual FEC ledgers)
- **Japanese Yayoi (弥生会計) / freee CSV (`.csv`)** (half-width ASCII numerals, `YYYY/MM/DD`)

> **Free 2027 Tax-Season Download (Zero Signup, Zero Macros):**
> - **[2027 Tax-Season Bank Reconciliation & 0.00 Audit Ledger (.xlsx, 4 Sheets, 1,912 Live Formulas)](./templates/StmtVerify-2027-Tax-Season-Bank-Reconciliation-Template.xlsx)** — Ready for **UK HMRC Self Assessment (Jan 31 SA103F)**, **US QuickBooks Online / Xero 3-Col & 4-Col CSV**, and **EU Exact Online / DATEV** reconciliation with automatic `0.00` closing balance checks.
>
> **Want to validate, repair, or convert accounting files instantly without installing Python?**
> Use our **9 browser utilities + 2 spreadsheet add-ons + 2 Excel templates (13 free tools)** — all browser utilities run entirely in local JavaScript with no server upload and zero signup (also embeddable via 1-line `<iframe>` on [`/partners`](https://stmtverify.com/partners)), paired with native spreadsheet add-ons for **[Google Sheets](https://stmtverify.com/tools/google-sheets-bank-statement-addon)** and **[Microsoft Excel](https://stmtverify.com/tools/excel-bank-statement-addin)**, free zero-signup Excel templates ([12-Month Bank Reconciliation](https://stmtverify.com/tools/bank-balance-reconciliation-excel-template) & [Expense Reimbursement](https://stmtverify.com/tools/expense-reimbursement-excel-template)), plus official **[Chrome](https://chromewebstore.google.com/detail/obfkjcgbdlndficoikgpkacmkkjfhbfj)**, **[Edge](https://microsoftedge.microsoft.com/addons/detail/cmdoabhidiglpnopledmfkhlbonndhim)** & **[Firefox](https://addons.mozilla.org/en-US/firefox/addon/stmtverify-bank-pdf-excel/)** browser extensions:
> - **[PDF Digital vs Image-Only Pre-Flight Checker](https://stmtverify.com/tools/pdf-digital-vs-scanned-detector)** — Inspect embedded PDF text layers locally in your browser to verify whether a bank PDF is native digital for exact cent reconciliation
> - **[Bank Balance Continuity Checker](https://stmtverify.com/tools/statement-balance-continuity-checker)** — Audit row-by-row running balance continuity on any bank CSV/TSV export and pinpoint exact discrepancy dates locally
> - **[Multi-Currency Bank CSV Normalizer](https://stmtverify.com/tools/multi-currency-csv-column-normalizer)** — Auto-detect semicolons, EU `1.234,56` vs US `1,234.56` decimals, and sign flips into QuickBooks, Xero, or Excel CSV locally
> - **[EU XRechnung, Peppol & ZUGFeRD E-Invoice Validator](https://stmtverify.com/tools/xrechnung-peppol-validator)** — Validate `EN 16931` UBL 2.1, UN/CEFACT CII & ZUGFeRD PDF/A-3 e-invoices (`BR-DE` Leitweg-ID & exact cent math) locally
> - **[QuickBooks Error Code & Bank Charge Decoder](https://stmtverify.com/tools/qbo-error-code-decoder)** — Instant offline lookup for **40 QuickBooks error codes** (`OL-205`–`OLS-0001`, `Error 101`–`9999`, duplicate `<FITID>`) & cryptic bank/Intuit charge descriptors (paste entire error banners)
> - **[Accounting File Validator](https://stmtverify.com/tools/accounting-file-validator)** — Check `.qbo`, `.ofx`, `CAMT.053`, `MT940`, `DATEV`, `Xero`, French `Pennylane / Indy / PCG CSV` & `Yayoi` errors locally
> - **[CSV to QuickBooks `.QBO` / `.OFX` Converter](https://stmtverify.com/tools/csv-to-qbo-converter)** — Convert any bank CSV (single Amount or Debit/Credit) with guaranteed unique `<FITID>`s
> - **[`.QBO` / `.OFX` Duplicate `<FITID>` Fixer](https://stmtverify.com/tools/qbo-fitid-fixer)** — Auto-repair colliding `<FITID>` tags & inject `<INTU.BID>` so QuickBooks stops skipping rows
> - **[SWIFT MT940 (`.sta`) Viewer & Excel CSV](https://stmtverify.com/tools/mt940-to-excel)** — Parse European `.sta`/`.mt940` files, prove exact cent balance & export Excel CSV
>
> **Starting from digital or scanned bank, credit card, PayPal, Revolut, or Payoneer PDFs — or batch travel receipts? (16 Native Languages, Zero Bank OAuth)**
> - **[StmtVerify (stmtverify.com)](https://stmtverify.com/)** ([Plans & Pricing](https://stmtverify.com/pricing)) — **Zero File Storage** bank PDF parsing for both native digital PDFs (instant exact `Opening + Credits − Debits = Closing` cent proof) and scanned statements (automated OCR extraction + `0.00` balance-audit mismatch flagging for quick review; files processed in memory and deleted immediately after export), **ISO 20022 `CAMT.053`**, `50+` bank `INTU.BID` `.QBO`/`.OFX`, **local in-browser bank-to-receipt cross-reconciliation** (outputs Missing Receipt Checklist without bank OAuth), check-number gap audit, and 12-month continuity checks.
> - **[ReceiptVerified (stmtverify.com/receipts/)](https://stmtverify.com/receipts/)** — Multi-receipt photo splitting, direct `.ZIP` & `.EML` email invoice drop, mixed tax-rate (`8% + 10%`) & Japan `T+13` / EU VAT checks, **23-currency offline historical FX by transaction date**, audit-renamed original `.ZIP` bundle + 4-Up A4 printable attachment PDF (one pass unlocks both sites).

---

## Why Bank Statement Imports Fail in Accounting Software (Quick Reference)

| Region & Software | Target Format | #1 Import Failure Pitfall | Required Rule |
| :--- | :--- | :--- | :--- |
| **US — QuickBooks Online / Desktop** | `.qbo` (Web Connect) | Duplicate `<FITID>` causes silently skipped rows | Unique `<FITID>` per transaction; exact `<BALAMT>` & `<TRNAMT>` decimal precision |
| **Canada / AU / NZ — Wave, Sage 50, MYOB** | `.ofx` | Date column ambiguity (`MM/DD` vs `DD/MM`) | ISO-style `YYYYMMDD` `<DTPOSTED>` timestamps inside `<STMTTRN>` |
| **UK / NZ / SG / HK — Xero & FreeAgent** | Xero `.csv` | Missing asterisk headers or US/UK date swaps | Exact `*Date` (unambiguous ISO `YYYY-MM-DD`, also accepts `DD/MM/YYYY`), `*Amount` (signed decimal), `Payee`, `Description` |
| **Germany / Austria — DATEV & Lexoffice** | `DATEV EXTF .csv` | Period decimals broken in German Excel/DATEV | Semicolon `;` delimiter, comma decimals (`4820,50`), explicit `S`/`H` column, SKR03 accounts |
| **Switzerland — Bexio, Abacus & Crésus** | `SWIFT MT940 (.sta)` | Apostrophe thousands (`CHF 12'450.50`) parsed as text | Strip apostrophes into comma-decimal MT940 `:60F:` / `:61:` / `:62F:` cent-exact balance proof |
| **Netherlands / Belgium — Exact & Moneybird** | `SWIFT MT940 (.sta)` | `Af` / `Bij` unsigned columns inverted | Strict `D` (Debit / Af) vs `C` (Credit / Bij) indicators with `:60F:` → `:62F:` cent proof |
| **France — Pennylane, Indy & PCG CSV** | Semicolon `.csv` | Broken accents & decimal commas in Excel FR | UTF-8 BOM encoding, `;` separator, `JJ/MM/AAAA`, comma decimal amounts (bank CSV import; not a statutory 18-col DGFiP FEC ledger) |
| **Japan — 弥生会計 (Yayoi) & freee** | Accounting `.csv` | Full-width numerals (`１２，４５０`) & Wareki dates | Normalized half-width ASCII integers (`¥`), `YYYY/MM/DD`, UTF-8 BOM safe |
| **Cross-Border Wallets (PayPal, Revolut, Payoneer)** | 4-Col Gross / Fee / Net | Net-only import hides deductible processing fees | Split PayPal `Gross + Fee = Net` into separate revenue + fee ledger rows so running balance reconciles to `0.00` |

---

## Zero-Dependency CLI Validator & Libraries (PyPI + npm)

Available on **[PyPI (`bank-statement-spec`)](https://pypi.org/project/bank-statement-spec/)** (Python 3.9+, zero dependencies) and **[npm (`bank-statement-spec`)](https://www.npmjs.com/package/bank-statement-spec)** (Node.js 18+, zero dependencies):

```bash
# Python (PyPI)
pip install bank-statement-spec
bank-statement-spec examples/sample_swiss_mt940.sta

# Node.js / TypeScript (npm)
npx bank-statement-spec examples/sample_us_quickbooks.qbo
```

### Zero-Dependency GitHub Action (CI Gate)

Validate QuickBooks `.qbo`, `.ofx`/`.qfx`, ISO 20022 `camt.053` XML, SWIFT `MT940`, German `DATEV EXTF`, `Xero`, French `Pennylane / Indy / PCG Semicolon CSV`, and Japanese `Yayoi` exports automatically on every pull request with zero external dependencies or API keys:

```yaml
name: Validate Accounting Exports
on: [push, pull_request]
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: lerenhuan-hash/bank-statement-format-spec@v1
        with:
          files: "exports/*.qbo exports/*.sta exports/*.csv"
```

### Usage (Standalone Script or Installed CLI)

```bash
# Auto-detect format (.sta/.mt940, .qbo/.ofx/.qfx, ISO 20022 camt.053 .xml, DATEV EXTF, Xero, French Pennylane/Indy/PCG CSV, or Yayoi CSV)
python validate_statement_export.py path/to/export.sta

# Explicitly specify format
python validate_statement_export.py --format mt940 examples/sample_swiss_mt940.sta
python validate_statement_export.py --format ofx examples/sample_us_quickbooks.qbo
python validate_statement_export.py --format camt053 path/to/statement_camt053.xml
python validate_statement_export.py --format datev examples/sample_de_datev_extf.csv
python validate_statement_export.py --format xero examples/sample_uk_xero.csv
python validate_statement_export.py --format fec examples/sample_fr_fec.csv
python validate_statement_export.py --format yayoi examples/sample_jp_yayoi.csv

# Run Python unit tests + Node.js ESM tests
python test_validator.py
cd npm && npm test
```

### What It Checks

1. **MT940 (`.sta` / `.mt940`)**: Required SWIFT tags (`:20:`, `:25:`, `:60F:`, `:62F:`), multi-statement block splitting (`:20:` & repeated `:60F:`), space-padded `:61:` entry dates, and exact `Decimal` cent-reconciliation `Opening (:60F:) + Credits (:61: C) − Debits (:61: D) == Closing (:62F:)`.
2. **OFX / QuickBooks `.qbo` / `.qfx` (v1 SGML & v2 XML)**: `<OFX>`, `<STMTTRN>`, `<TRNAMT>`, `<DTPOSTED>`, `<FITID>`, duplicate `<FITID>` collision detection, unescaped `&` / ASCII control chars (`OL-221`/`OL-222`), `<=32`-char `<NAME>` limit, `<=255`-char `<MEMO>` limit, and `<INTU.BID>` (`OL-301`) checks.
3. **ISO 20022 `camt.053` (`.xml`)**: XXE `DOCTYPE`/`ENTITY` rejection, multi-statement `<Stmt>` parsing, `OPBD`/`PRCD` opening & `CLBD` closing exact `Decimal` balance reconciliation (skipping `PDNG`/`INFO` entries).
4. **DATEV EXTF (`.csv`)**: `EXTF` metadata header & `WJ-Beginn` fiscal-year range, semicolon `;` column structure, German comma decimals, positive `Umsatz` + strict `S` / `H` markers, `TTMM` `Belegdatum`, and `<=60`-char `Buchungstext`.
5. **Xero Bank CSV (`.csv`)**: Mandatory `*Date` (ISO `YYYY-MM-DD` / regional) and `*Amount` asterisk headers, numeric validation, and spreadsheet formula-injection safety checks.
6. **French Pennylane / Indy / PCG Semicolon CSV (`.csv`, CLI alias `--format fec`)**: Semicolon `;` structure and French comma-decimal compliance for bank-statement imports (note: distinct from the 18-column statutory DGFiP Art. L47 A-1 annual FEC ledger).
7. **Japanese Yayoi / freee CSV (`.csv`)**: Full-width numeral (`０-９`) rejection, `YYYY/MM/DD` dates, and numeric validation.

---

## MCP Server & Glama Listing

[![StmtVerify MCP Connector on Glama](https://glama.ai/mcp/connectors/io.github.lerenhuan-hash/stmtverify/badges/score.svg)](https://glama.ai/mcp/connectors/io.github.lerenhuan-hash/stmtverify)

**StmtVerify Accounting & Bank Statement Reconciliation MCP** (`io.github.lerenhuan-hash/stmtverify`, manifest in [`server.json`](server.json)) exposes a stateless, keyless Streamable HTTP endpoint at `https://stmtverify.com/mcp` for Digital & Scanned Bank PDF -> Excel/CSV/QBO/Xero/MT940 workflows with automatic `0.00` balance-audit verification (flags any OCR/parse mismatch before import), accounting/e-invoice validation (`QBO`/`OFX`, `CAMT.053`, `MT940`, `DATEV`, `Xero`, `XRechnung`), QuickBooks error decoding, and receipt tax verification.

View the official **[StmtVerify Glama MCP Listing](https://glama.ai/mcp/connectors/io.github.lerenhuan-hash/stmtverify)** before connecting to:

- Browse all 5 exposed tools (`validate_accounting_or_einvoice_file`, `reconcile_and_export_statement`, `parse_digital_statement_pdf_base64`, `decode_accounting_error_or_charge`, `verify_receipts_and_tax_summary`) and check its **Glama quality score**
- Test the live MCP server online using **[MCP Inspector](https://glama.ai/mcp/inspector)** without installing anything locally

```json
{
  "mcpServers": {
    "stmtverify": {
      "url": "https://stmtverify.com/mcp"
    }
  }
}
```

---

## Direct Regional PDF & Cross-Border Wallet Guides

### QuickBooks `.QBO` Troubleshooting, Catch-Up & Mortgage Verification Guides
- **[40 Most Asked Bank Statement PDF, Receipt & Accounting Import Questions (Direct 50-Word Answer Reference)](docs/40-bank-statement-accounting-import-faq.md)** · **[Official MCP Registry Manifest (`server.json`)](server.json)**
- **[QuickBooks `.QBO` Import Errors Explained (`OL-221`, `OL-222`, `OL-301`, Missing `<INTU.BID>`, Duplicate `<FITID>`)](docs/quickbooks-qbo-import-errors.md)**
- **[How to Import More Than 90 Days of Bank Statements into QuickBooks Online (12-Month PDF Catch-Up)](docs/quickbooks-12-month-pdf-catchup.md)**
- **[Mortgage & Lending Bank Statement Continuity & Tamper Verification Spec (Non-QM 12-Month Cash Flow)](docs/mortgage-bank-statement-tamper-verification.md)**

### Regional Native-Language Technical Specifications (DE / JA / FR / ES / NL / IT)
- **Deutsch (DE / CH / AT)** — [DATEV EXTF & SWIFT MT940 Spezifikation (`Kontoauszug PDF -> DATEV / Bexio`)](docs/de-datev-extf-mt940-spec.md)
- **日本語 (JP)** — [弥生会計・freee・マネーフォワード銀行明細＆電子帳簿保存法CSV仕様](docs/ja-yayoi-freee-denchoho-spec.md)
- **Français (FR / BE / CH)** — [Spécification CSV Comptable Pennylane / Indy / PCG (`Relevé Bancaire PDF -> Excel & CSV`)](docs/fr-fec-pennylane-csv-spec.md)
- **Español (ES / LatAm)** — [Especificación Técnica de Extractos Bancarios (`BBVA / Santander PDF -> Excel & CSV`)](docs/es-bbva-santander-csv-spec.md)
- **Nederlands (NL / BE)** — [Technische Specificatie SWIFT MT940 (`.sta`) voor Exact Online & Moneybird](docs/nl-exact-mt940-spec.md)
- **Italiano (IT)** — [Specifica Tecnica Estratti Conto (`Intesa / UniCredit PDF -> Excel & Fatture in Cloud`)](docs/it-estratto-conto-fatture-csv-spec.md)

If you start from raw digital or scanned bank / corporate card PDFs (including password-protected statements):

- **Free QuickBooks Error Code & Bank-Charge Decoder (OL-205–OLSU-1013, Error 101–9999)**: https://stmtverify.com/tools/qbo-error-code-decoder
- **Free Browser-Only Accounting File Validator (Zero Upload)**: https://stmtverify.com/tools/accounting-file-validator
- **Browser-Based MoneyThumb Alternative (No Desktop Install — Bank PDF to QBO & Excel)**: https://stmtverify.com/lp/moneythumb-alternative-no-desktop-install
- **US Corporate Cards (Brex & Ramp Credit Card PDF → Reconciled QuickBooks `.QBO` & Excel)**: https://stmtverify.com/lp/brex-ramp-credit-card-pdf-to-qbo
- **Canada (RBC, TD, Scotiabank, BMO, CIBC → QuickBooks Canada, Wave & Sage 50 `.OFX` & Excel)**: https://stmtverify.com/lp/canada-bank-pdf-ofx
- **Belgium & Netherlands (KBC, Belfius, ING, Rabobank → Exact Online, Yuki & Octopus MT940 `.sta`)**: https://stmtverify.com/lp/belgium-netherlands-bank-pdf-to-exact-online-yuki-octopus
- **UK Business Accounts (Tide & Mettle PDF → Xero & FreeAgent CSV / Excel)**: https://stmtverify.com/lp/tide-mettle-uk-business-pdf-to-xero
- **Japan (三菱UFJ銀行 MUFG PDF → 弥生会計 / freee CSV & Excel)**: https://stmtverify.com/lp/mufg-pdf-to-yayoi-csv
- **Hong Kong, Singapore & Taiwan Audit (12-Month HSBC / Hang Seng / DBS PDF → Excel)**: https://stmtverify.com/lp/zh-hongkong-audit-bank-pdf-excel
- **Credit Card Expense Reimbursement Split (Filter Business Lines & Hide Personal Spend → Excel)**: https://stmtverify.com/lp/zh-credit-card-reimbursement-split-excel
- **Germany & Austria (Sparkasse, Volksbank, Commerzbank, Erste Bank → DATEV EXTF)**: https://stmtverify.com/lp/sparkasse-pdf-in-datev
- **Switzerland (UBS, PostFinance, Raiffeisen CHF → Bexio MT940 `.sta`)**: https://stmtverify.com/lp/swiss-bexio-mt940-pdf
- **France (Crédit Agricole, BNP, BoursoBank, Shine → Pennylane / Indy / PCG CSV & OFX)**: https://stmtverify.com/lp/credit-agricole-pdf-excel
- **Full Bank & Accounting Format Directory**: https://stmtverify.com/directory

## License

MIT License — free for personal, bookkeeping firm, and commercial integration use.
