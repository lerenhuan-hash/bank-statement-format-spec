# Mortgage & Lending Bank Statement Continuity & Tamper Verification Spec

> Practical open specification for deterministic **integer-cent reconciliation**, **12-month cross-statement continuity**, and **NSF/Overdraft risk extraction** on borrower bank statement PDFs (US Non-QM 12/24-month bank statement loans, UK self-employed affordability, Australia low-doc / APRA checks, Canada B-lender cash-flow verification).

## 1. Core Mathematical Invariants

Never reconcile financial statements with IEEE-754 floating-point numbers (`float`). Convert every parsed monetary amount to **signed integer minor units (cents / pence)** before running any check.

### Invariant A — Single-Statement Conservation Law
```text
OpeningBalance_cents + sum(Credit_cents) - sum(Debit_cents) == ClosingBalance_cents
```
Any non-zero residual (`variance != 0`) immediately indicates either:
1. Missing transaction lines / skipped PDF pages,
2. OCR misread digits on scanned statements, or
3. **Altered / tampered PDF line items** where an amount was edited without recomputing totals.

### Invariant B — Row-by-Row Running Balance Continuity
For every consecutive transaction row `i` (sorted chronologically):
```text
RunningBalance[i - 1]_cents + SignedAmount[i]_cents == RunningBalance[i]_cents
```
Checking row-level transitions pinpoints the exact page and line number of a fabricated deposit or deleted NSF fee—even if someone tried to fudge the final summary box.

### Invariant C — 12-Month Cross-Statement Chain Integrity
When underwriting 12 or 24 consecutive monthly PDFs:
```text
Statement[m].ClosingBalance_cents == Statement[m + 1].OpeningBalance_cents
Statement[m].PeriodEndDate + 1 day == Statement[m + 1].PeriodStartDate
```
Catches omitted months, swapped account numbers, or mismatched statement versions.

## 2. Underwriting Risk Signals to Extract Automatically

| Signal | Common Statement Descriptors | Underwriting Impact |
|---|---|---|
| **NSF / Overdraft Events** | `NSF`, `NON-SUFFICIENT FUNDS`, `OVERDRAFT FEE`, `OD FEE`, `RETURNED ITEM`, `UNPAID DIRECT DEBIT`, `FRAIS DE REJET` | Most US Non-QM lenders cap NSF events (e.g., `<= 3` in 12 months, `0` in last 30–60 days). |
| **Large Deposit Sourcing Alerts** | Single credit `>= max(50% avg monthly inflow, $1,000)` | Fannie Mae & Non-QM underwriters require paper-trail sourcing letters for non-payroll large deposits. |
| **Inter-Account Transfers** | `ONLINE TRANSFER FROM`, `INTERNAL XFER`, `ZELLE FROM SELF`, `WISE TRANSFER` | Must be isolated from true operating business deposits so income is not double-counted. |
| **Duplicate Same-Day Rows** | Identical `(Date, SignedAmount_cents, NormalizedPayee)` | Flags accidental overlapping statement imports or duplicate charges. |

## 3. Privacy & Retention Baseline (GLBA / GDPR / APRA)

Borrower bank statements contain sensitive financial PII. Prefer **volatile-RAM-only processing** (no persistent database storage, no account lock-in) or local client-side validation.

## 4. Reference Tools

- **Mortgage Broker 12-Month Cash-Flow & Tamper Verifier (Volatile RAM, White-Label Summary PDF + Excel)**: https://stmtverify.com/lp/mortgage-broker-bank-statement-cash-flow-verifier
- **100% Free Browser-Only Accounting File Validator (Zero Upload)**: https://stmtverify.com/tools/accounting-file-validator
- **Free Browser-Only CSV to QuickBooks `.QBO` Converter**: https://stmtverify.com/tools/csv-to-qbo-converter
