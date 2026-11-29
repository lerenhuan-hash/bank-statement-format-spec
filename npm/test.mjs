import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import {
  auditSheetTransactions,
  detectColumns,
  escapeQboXml,
  generateQboFile,
  generateXeroCsv,
  parseCsvText,
  parseMt940Text,
  validateMt940Text,
  validateQboText,
} from './index.mjs';

const EXAMPLES_DIR = path.resolve(import.meta.dirname, '..', 'examples');

test('Validates real US QuickBooks .QBO sample', () => {
  const qbo = fs.readFileSync(path.join(EXAMPLES_DIR, 'sample_us_quickbooks.qbo'), 'utf8');
  const res = validateQboText(qbo, { requireIntuBid: true });
  assert.equal(res.ok, true, JSON.stringify(res));
});

test('Validates real Swiss SWIFT MT940 .sta sample to 0.00 variance', () => {
  const sta = fs.readFileSync(path.join(EXAMPLES_DIR, 'sample_swiss_mt940.sta'), 'utf8');
  const res = validateMt940Text(sta);
  assert.equal(res.ok, true, JSON.stringify(res));
  assert.equal(res.info.variance, 0);
});

test('Generates valid .QBO escaping XML entities safely within 32 chars (no OL-221)', () => {
  const name = 'A'.repeat(29) + '&CO LTD';
  const esc = escapeQboXml(name, 32);
  assert.ok(esc.length <= 32);
  assert.ok(!esc.endsWith('&') && !esc.endsWith('&am'));
  const qbo = generateQboFile([
    { date: '2026-10-05', description: 'AT&T & Partners LLC', cents: -4995, balCents: 100005 },
    { date: '2026-10-05', description: 'AT&T & Partners LLC', cents: -4995, balCents: 95010 },
  ], { accountType: 'CHECKING', intuBid: '3000' });
  const res = validateQboText(qbo, { requireIntuBid: true });
  assert.equal(res.ok, true, JSON.stringify(res));
  assert.equal(res.info.transactionCount, 2);
});

test('Catches duplicate FITID and unescaped & in malformed QBO', () => {
  const bad = '<OFX><STMTTRN><FITID>1<NAME>A & B</STMTTRN><STMTTRN><FITID>1<NAME>OK</STMTTRN></OFX>';
  const res = validateQboText(bad, { requireIntuBid: true });
  assert.equal(res.ok, false);
  assert.ok(res.errors.some((e) => e.includes('INTU.BID')));
  assert.ok(res.errors.some((e) => e.includes('Duplicate')));
  assert.ok(res.errors.some((e) => e.includes('OL-221')));
});

test('Audits CSV balance continuity & catches formula injection in Xero CSV', () => {
  const csv = 'Date,Description,Credit,Debit,Balance\n2026-10-01,=CMD() Evil,100.00,,100.00\n2026-10-02,Break,,10.00,50.00\n';
  const grid = parseCsvText(csv);
  const map = detectColumns(grid[0]);
  const rep = auditSheetTransactions(grid.slice(1), map);
  assert.equal(rep.isBalanced, false);
  assert.deepEqual(rep.mismatchRows, [3]);
  const xero = generateXeroCsv([{ date: '2026-10-01', description: '=SUM(1,2)', cents: 10000 }]);
  assert.ok(xero.includes('"\'=SUM(1,2)"'));
});

test('CLI validates QBO and MT940 samples with exit code 0', () => {
  const outQbo = execFileSync('node', [path.resolve(import.meta.dirname, 'bin/cli.mjs'), path.join(EXAMPLES_DIR, 'sample_us_quickbooks.qbo')], { encoding: 'utf8' });
  assert.ok(outQbo.includes('Status: PASS'));
  const outMt = execFileSync('node', [path.resolve(import.meta.dirname, 'bin/cli.mjs'), path.join(EXAMPLES_DIR, 'sample_swiss_mt940.sta')], { encoding: 'utf8' });
  assert.ok(outMt.includes('Status: PASS'));
});
