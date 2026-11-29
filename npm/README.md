# bank-statement-spec

Zero-dependency JavaScript/Node.js library and CLI for validating and generating bank statement accounting imports with **deterministic integer-cent arithmetic**:

- **QuickBooks `.QBO` / `.OFX` Validator & Generator**: Catches unescaped `&` (`OL-221` / `OL-222`), missing `<INTU.BID>` (`OL-301`), `>32`-char `<NAME>` truncation, and duplicate `<FITID>` silent row skipping.
- **SWIFT MT940 (`.sta` / `.mt940`) Parser & Verifier**: Exact `:60F:` / `:61:` / `:86:` / `:62F:` balance continuity check (`0.00` variance proof) for UBS, PostFinance, ING, Rabobank, Sparkasse & Bexio.
- **Spreadsheet / CSV Balance Continuity Auditor**: Detects row-by-row balance breaks (`Opening + Credits - Debits != Closing`) and suspected same-day duplicates in integer cents.
- **Xero Bank Statement `.CSV` Generator**: Neutralizes Excel/CSV formula injection (`CWE-1236`).

> **Online Browser-Only Tools (Zero Upload, 100% Local JS):**
> - Free Accounting File Validator: https://stmtverify.com/tools/accounting-file-validator
> - Free 40-Code QuickBooks Error Decoder: https://stmtverify.com/tools/qbo-error-code-decoder
> - Convert raw Bank/Card/Wise/PayPal PDFs & scans in volatile RAM: https://stmtverify.com/

## Quick Start (CLI)

```bash
npx bank-statement-spec ./statement.qbo
npx bank-statement-spec ./ubs_statement.sta
npx bank-statement-spec ./bank_export.csv
```

## Library Usage (ESM)

```js
import {
  validateQboText,
  validateMt940Text,
  generateQboFile,
  generateXeroCsv,
  auditSheetTransactions,
  detectColumns,
  parseCsvText,
} from 'bank-statement-spec';

const qbo = generateQboFile([
  { date: '2026-10-01', description: 'AT&T Business Fiber', cents: -12900, balCents: 1481680 },
], { accountType: 'CHECKING', intuBid: '3000' });

const check = validateQboText(qbo, { requireIntuBid: true });
console.log(check); // { ok: true, errors: [], info: { intuBid: '3000', transactionCount: 1 } }
```

## License

MIT — Maintained by [StmtVerify](https://stmtverify.com/) ([GitHub Repository](https://github.com/lerenhuan-hash/bank-statement-format-spec)).
