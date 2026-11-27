# How to Import More Than 90 Days of Bank Statements into QuickBooks Online (12-Month PDF Catch-Up)

QuickBooks Online's live bank feed typically only imports the last **90 days** of history when first connected. When catching up 6–12 months of Chase, Bank of America, Wells Fargo, Amex, Capital One, PayPal, or Wise statements before tax season, follow this deterministic checklist so your reconciliation closes with **`$0.00` variance**.

---

## 1. Deterministic Pre-Import Invariants

Before uploading any converted `.QBO` or CSV into QuickBooks:

1. **Per-Statement Balance Continuity**: Verify in exact integer cents (`Decimal`):
   ```text
   Opening Balance + Total Credits − Total Debits == Closing Balance
   ```
2. **Inter-Month Continuity**: Across January → December statements, verify `Month[i].Closing == Month[i+1].Opening` and deduplicate boundary transactions printed on consecutive statements.
3. **Credit Card Sign Polarity**: Ensure purchases are negative (`DEBIT`) and repayments are positive (`CREDIT`), preventing doubled balances inside QuickBooks.
4. **Unique Deterministic `<FITID>` + Active `<INTU.BID>`**: Prevent silent row skipping and `OL-221`/`OL-301` Web Connect rejections.

---

## 2. Free Local Tools & PDF Workflow

- **Free Browser-Only QuickBooks Error Code Decoder (32 codes + bank descriptors)**: [https://stmtverify.com/tools/qbo-error-code-decoder](https://stmtverify.com/tools/qbo-error-code-decoder)
- **Free Browser-Only CSV → `.QBO/.OFX` Converter** (zero server upload): [https://stmtverify.com/tools/csv-to-qbo-converter](https://stmtverify.com/tools/csv-to-qbo-converter)
- **Free Browser-Only `.QBO` FITID & `OL-221` Fixer**: [https://stmtverify.com/tools/qbo-fitid-fixer](https://stmtverify.com/tools/qbo-fitid-fixer)
- **Free Browser-Only Accounting File Validator**: [https://stmtverify.com/tools/accounting-file-validator](https://stmtverify.com/tools/accounting-file-validator)
- **Paid Volatile-RAM Bank PDF & Batch Receipt Tools** (same domain — handles digital PDFs, encrypted PDFs, scans, and iPhone `.HEIC` photos in volatile RAM with zero signup, 1-click demo, 6 free real downloadable sample outputs, and a `$9.90` 7-day non-renewing pass):
  - 12-Month QuickBooks Bank PDF Catch-Up → `.QBO` / Excel / Cash-Flow PDF: [https://stmtverify.com/lp/quickbooks-12-month-catch-up-bank-pdf](https://stmtverify.com/lp/quickbooks-12-month-catch-up-bank-pdf)
  - Batch Receipt Photos (up to 30) → `=SUMIFS` Excel + numbered 4-Up A4 Printable PDF: [https://stmtverify.com/receipts/](https://stmtverify.com/receipts/)

---

## 3. QuickBooks Online Upload Steps

1. Open **Transactions → Bank transactions → Link account dropdown → Upload from file**.
2. Upload your validated `.QBO` file and select the target Checking or Credit Card account.
3. Spot-check the first 3 rows' **Spent / Received** direction before confirming import.
4. Run **Reconcile** against your year-end statement closing balance.
