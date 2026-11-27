# QuickBooks `.QBO` Import Errors Explained: OL-221, OL-222, OL-301, Missing `<INTU.BID>`, and Duplicate `<FITID>`

A practical technical reference for fixing QuickBooks Online and QuickBooks Desktop Web Connect (`.QBO` / `.OFX`) import rejections and silent missing transactions.

---

## Quick Diagnostic Table

| Symptom / Error Code | Root Cause in `.QBO` / `.OFX` File | Deterministic Fix |
|---|---|---|
| **Transactions silently skipped (no error dialog)** | Duplicate `<FITID>` values across rows or overlapping monthly batches | Regenerate deterministic unique `<FITID>` per transaction (including same-day occurrence index) |
| **Error `OL-221` / `OL-222`** | Unescaped `&`, `<`, `>` inside `<NAME>` / `<MEMO>` (e.g., `AT&T`, `H&M`) or invalid SGML/XML characters | XML-escape `&` → `&amp;` and sanitize control chars / enforce safe `<NAME>` length |
| **Error `OL-301` / Unable to verify Financial Institution** | Missing or expired `<INTU.BID>` tag under `<SONRS>` | Inject a valid active `<INTU.BID>` header (e.g. `<INTU.BID>3000</INTU.BID>`) |
| **Flipped expenses / deposits on Credit Cards** | Credit card statement charges exported as positive `+` instead of negative `-` debits | Invert credit card polarity so purchases are negative (`DEBIT`) and payments are positive (`CREDIT`) |
| **Bank feed only pulls last 90 days** | Intuit bank-feed cutoff on initial connection | Batch-convert prior 6–12 monthly bank PDFs into one cent-reconciled `.QBO` with continuity proof |

---

## 1. Duplicate `<FITID>` (Silent Row Dropping)

QuickBooks treats `<FITID>` inside each `<STMTTRN>` block as a permanent deduplication key per account:

```xml
<STMTTRN>
  <TRNTYPE>DEBIT
  <DTPOSTED>20261015120000
  <TRNAMT>-49.00
  <FITID>20261015-fnv1a-9a3f01-0
  <NAME>STRIPE PAYOUT FEE
</STMTTRN>
```

If two same-day identical charges (or a re-exported overlapping month) reuse the same `<FITID>`, QuickBooks silently skips the second row without warning.

**Local zero-upload repair**:
- Instant 32-code QuickBooks Error & Charge Decoder (100% browser-local, zero upload): [StmtVerify QuickBooks Error Code Decoder](https://stmtverify.com/tools/qbo-error-code-decoder)
- Browser repair tool (100% client-side JS, zero server upload): [StmtVerify .QBO Duplicate FITID & OL-221 Fixer](https://stmtverify.com/tools/qbo-fitid-fixer)
- Full multi-format validator (`.QBO`, `.OFX`, SWIFT MT940 `.sta`, DATEV EXTF, Xero CSV, French FEC, Yayoi): [StmtVerify Accounting File Validator](https://stmtverify.com/tools/accounting-file-validator)
- Or run our zero-dependency MIT Python CLI from this repo:

```bash
python validate_statement_export.py --format ofx path/to/statement.qbo
```

---

## 2. Unescaped Ampersands (`OL-221` / `OL-222`)

```xml
<!-- Rejects in QuickBooks Web Connect -->
<NAME>AT&T MOBILITY</NAME>

<!-- Clean Web Connect XML/SGML -->
<NAME>AT&amp;T MOBILITY</NAME>
```

Always entity-escape `&`, `<`, and `>` in `<NAME>` and `<MEMO>`, strip non-printable control characters, and format `<DTPOSTED>` strictly as `YYYYMMDD` or `YYYYMMDDHHMMSS`.

---

## 3. Converting Bank CSVs or PDFs into Clean `.QBO`

- **Have a bank CSV?** Convert it 100% locally in your browser with deterministic FNV-1a `<FITID>`s using the free [CSV to QuickBooks `.QBO/.OFX` Converter](https://stmtverify.com/tools/csv-to-qbo-converter).
- **Only have bank/credit card/Wise/PayPal PDFs or scans?** See [12-Month QuickBooks PDF Catch-Up Guide](./quickbooks-12-month-pdf-catchup.md) or test [StmtVerify](https://stmtverify.com/) (volatile RAM, zero signup, deterministic `Opening + Credits − Debits = Closing` `$0.00` variance check, `$9.90` 7-day non-renewing pass, 6 free sample outputs).
