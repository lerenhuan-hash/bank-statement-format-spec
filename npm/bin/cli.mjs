#!/usr/bin/env node
import fs from 'node:fs';
import path from 'node:path';
import {
  auditSheetTransactions,
  detectColumns,
  parseCsvText,
  validateMt940Text,
  validateQboText,
} from '../index.mjs';

const args = process.argv.slice(2);
if (args.length === 0 || args.includes('-h') || args.includes('--help')) {
  console.log(`bank-statement-spec v1.3.0 — Zero-dependency accounting file validator
Usage:
  bank-statement-spec <file.qbo | file.ofx | file.sta | file.mt940 | file.csv>

Free browser-only validator (0-byte upload) & PDF converter:
  https://stmtverify.com/tools/accounting-file-validator`);
  process.exit(0);
}

const filePath = path.resolve(args[0]);
if (!fs.existsSync(filePath)) {
  console.error(`[ERROR] File not found: ${filePath}`);
  process.exit(2);
}

const text = fs.readFileSync(filePath, 'utf8');
const ext = path.extname(filePath).toLowerCase();

let result;
let format;
if (ext === '.qbo' || ext === '.ofx' || text.toUpperCase().includes('<OFX>')) {
  format = 'QBO/OFX';
  result = validateQboText(text, { requireIntuBid: ext === '.qbo' });
} else if (ext === '.sta' || ext === '.mt940' || text.includes(':60F:')) {
  format = 'MT940';
  result = validateMt940Text(text);
} else {
  format = 'CSV';
  const grid = parseCsvText(text);
  const map = detectColumns(grid[0] || []);
  const rep = auditSheetTransactions(grid.slice(1), map);
  result = {
    ok: rep.checkedCount > 0 && rep.mismatchRows.length === 0,
    errors: rep.findings.map((f) => `Row ${f.row} [${f.type}]: ${f.detail}`),
    info: { checkedCount: rep.checkedCount, totalCredits: rep.totalCredits, totalDebits: rep.totalDebits, balanceBreaks: rep.mismatchRows.length },
  };
}

console.log(`Format: ${format} | File: ${path.basename(filePath)} | Status: ${result.ok ? 'PASS' : 'FAIL'}`);
for (const [k, v] of Object.entries(result.info || {})) {
  console.log(`  ${k}: ${v}`);
}
for (const err of result.errors || []) {
  console.log(`  [!] ${err}`);
}
process.exit(result.ok ? 0 : 1);
