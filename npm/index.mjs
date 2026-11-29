/**
 * bank-statement-spec (v1.3.0) — Zero-dependency JS library for:
 * - Deterministic integer-cent bank statement balance continuity & duplicate auditing
 * - QuickBooks .QBO / OFX Web Connect generation & validation (OL-221 XML escape, unique <FITID>, <INTU.BID>)
 * - Xero Bank Statement CSV generation & CWE-1236 formula-injection protection
 * - SWIFT MT940 (.sta / .mt940) multi-statement parsing & :60F:/:62F: mathematical verification
 *
 * Free zero-upload browser tools & PDF reconciler: https://stmtverify.com/
 * License: MIT
 */

const RAW_AMP_RE = /&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);)/;
const CTRL_CHAR_RE = /[\x00-\x08\x0b\x0c\x0e-\x1f]/;

export function parseMoneyToCents(raw) {
  if (raw === null || raw === undefined) return null;
  let s = String(raw).trim();
  if (!s || s === '-' || s === '—' || s === '--') return null;

  let negative = false;
  if (s.startsWith('(') && s.endsWith(')')) {
    negative = true;
    s = s.slice(1, -1).trim();
  }
  if (/\b(DR|D)\b$/i.test(s)) {
    negative = true;
    s = s.replace(/\b(DR|D)\b$/i, '').trim();
  } else if (/\b(CR|C)\b$/i.test(s)) {
    s = s.replace(/\b(CR|C)\b$/i, '').trim();
  }
  if (s.endsWith('-')) {
    negative = true;
    s = s.slice(0, -1).trim();
  }
  if (s.startsWith('-')) {
    negative = true;
    s = s.slice(1).trim();
  } else if (s.startsWith('+')) {
    s = s.slice(1).trim();
  }

  s = s.replace(/[A-Z]{3}/gi, '').replace(/[$€£¥₹CHF\s']/g, '').trim();
  if (!s) return null;

  const lastComma = s.lastIndexOf(',');
  const lastDot = s.lastIndexOf('.');
  if (lastComma > lastDot && s.length - lastComma - 1 <= 2) {
    s = s.replace(/\./g, '').replace(',', '.');
  } else {
    s = s.replace(/,/g, '');
  }
  if (!/^\d+(\.\d+)?$/.test(s)) return null;

  const parts = s.split('.');
  const whole = parseInt(parts[0], 10);
  const fracStr = (parts[1] || '').padEnd(2, '0').slice(0, 2);
  const frac = parseInt(fracStr || '0', 10);
  const cents = whole * 100 + frac;
  return negative ? -cents : cents;
}

export function centsToNumber(cents) {
  return Math.round(cents) / 100;
}

export function normalizeDateYMD(raw, dateOrder = 'MDY') {
  const s = String(raw || '').trim();
  if (!s) return null;

  let m = s.match(/^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})/);
  if (m) return `${m[1]}-${m[2].padStart(2, '0')}-${m[3].padStart(2, '0')}`;

  m = s.match(/^(\d{1,2})[-/.](\d{1,2})[-/.](\d{2,4})/);
  if (m) {
    const a = parseInt(m[1], 10);
    const b = parseInt(m[2], 10);
    let y = parseInt(m[3], 10);
    if (y < 100) y += y >= 70 ? 1900 : 2000;
    let month;
    let day;
    if (a > 12) { day = a; month = b; }
    else if (b > 12) { month = a; day = b; }
    else if (dateOrder === 'DMY') { day = a; month = b; }
    else { month = a; day = b; }
    if (month >= 1 && month <= 12 && day >= 1 && day <= 31) {
      return `${String(y).padStart(4, '0')}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
    }
  }

  const months = { jan: 1, feb: 2, mar: 3, apr: 4, may: 5, jun: 6, jul: 7, aug: 8, sep: 9, oct: 10, nov: 11, dec: 12 };
  m = s.match(/^(\d{1,2})\s+([A-Za-z]{3})[a-z]*[\s,]+(\d{2,4})/);
  if (m && months[m[2].toLowerCase()]) {
    let y = parseInt(m[3], 10);
    if (y < 100) y += 2000;
    return `${y}-${String(months[m[2].toLowerCase()]).padStart(2, '0')}-${m[1].padStart(2, '0')}`;
  }
  m = s.match(/^([A-Za-z]{3})[a-z]*\s+(\d{1,2})[\s,]+(\d{2,4})/);
  if (m && months[m[1].toLowerCase()]) {
    let y = parseInt(m[3], 10);
    if (y < 100) y += 2000;
    return `${y}-${String(months[m[1].toLowerCase()]).padStart(2, '0')}-${m[2].padStart(2, '0')}`;
  }
  return null;
}

export function fnv1aHex(str) {
  let h = 0x811c9dc5;
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 0x01000193) >>> 0;
  }
  return h.toString(16).padStart(8, '0');
}

export function escapeQboXml(str, maxLen = 255) {
  const clean = String(str || '').replace(/[\r\n\t\x00-\x1F]+/g, ' ').trim();
  let out = '';
  for (let i = 0; i < clean.length; i++) {
    const ch = clean[i];
    const token = ch === '&' ? '&amp;' : ch === '<' ? '&lt;' : ch === '>' ? '&gt;' : ch;
    if (out.length + token.length > maxLen) break;
    out += token;
  }
  return out;
}

export function detectColumns(headers) {
  const lower = headers.map((h) => String(h || '').trim().toLowerCase());
  const pick = (patterns) => {
    for (const pat of patterns) {
      const idx = lower.findIndex((h) => pat.test(h));
      if (idx !== -1) return idx;
    }
    return -1;
  };
  return {
    dateCol: pick([/\bdate\b/, /post.*date/, /trans.*date/, /datum/, /日付/, /取引日/]),
    descCol: pick([/desc/, /payee/, /merchant/, /memo/, /narrative/, /details/, /verwendung/, /摘要/]),
    amountCol: pick([/^net\s*amount$/, /^amount$/, /value/, /betrag/, /金額/]),
    creditCol: pick([/credit/, /deposit/, /inflow/, /money in/, /haben/, /入金/]),
    debitCol: pick([/debit/, /withdraw/, /outflow/, /money out/, /charge/, /soll/, /出金/]),
    balanceCol: pick([/balance/, /saldo/, /残高/]),
  };
}

export function parseCsvText(text) {
  const cleaned = String(text || '').replace(/^\uFEFF/, '');
  const firstLine = cleaned.split(/\r?\n/).find((l) => l.trim().length > 0) || '';
  const semi = (firstLine.match(/;/g) || []).length;
  const comma = (firstLine.match(/,/g) || []).length;
  const tab = (firstLine.match(/\t/g) || []).length;
  const delim = tab > Math.max(semi, comma) ? '\t' : semi > comma ? ';' : ',';

  const rows = [];
  let row = [];
  let field = '';
  let inQuotes = false;
  for (let i = 0; i < cleaned.length; i++) {
    const ch = cleaned[i];
    if (inQuotes) {
      if (ch === '"' && cleaned[i + 1] === '"') { field += '"'; i++; }
      else if (ch === '"') { inQuotes = false; }
      else { field += ch; }
    } else if (ch === '"') {
      inQuotes = true;
    } else if (ch === delim) {
      row.push(field.trim());
      field = '';
    } else if (ch === '\r' || ch === '\n') {
      if (ch === '\r' && cleaned[i + 1] === '\n') i++;
      row.push(field.trim());
      if (row.some((c) => c.length > 0)) rows.push(row);
      row = [];
      field = '';
    } else {
      field += ch;
    }
  }
  row.push(field.trim());
  if (row.some((c) => c.length > 0)) rows.push(row);
  return rows;
}

export function auditSheetTransactions(rows, mapping) {
  let totalCreditsCents = 0;
  let totalDebitsCents = 0;
  let checkedCount = 0;
  const parsed = [];
  const findings = [];
  const mismatchRows = [];
  const duplicateRows = [];
  const seenKeys = new Map();

  for (let i = 0; i < rows.length; i++) {
    const row = rows[i];
    const sheetRow = i + 2;
    const rawDate = mapping.dateCol >= 0 ? String(row[mapping.dateCol] || '').trim() : '';
    const desc = mapping.descCol >= 0 ? String(row[mapping.descCol] || '').trim() : '';
    if (/^(total|grand total|subtotal|summary|opening balance|closing balance)$/i.test(rawDate) || /^(total|grand total)$/i.test(desc)) {
      continue;
    }
    let netCents = mapping.amountCol >= 0 ? parseMoneyToCents(row[mapping.amountCol]) : null;
    if (netCents === null && (mapping.creditCol >= 0 || mapping.debitCol >= 0)) {
      const cred = mapping.creditCol >= 0 ? parseMoneyToCents(row[mapping.creditCol]) : null;
      const deb = mapping.debitCol >= 0 ? parseMoneyToCents(row[mapping.debitCol]) : null;
      if (cred !== null || deb !== null) netCents = Math.abs(cred || 0) - Math.abs(deb || 0);
    }
    if (netCents === null) continue;

    const balCents = mapping.balanceCol >= 0 ? parseMoneyToCents(row[mapping.balanceCol]) : null;
    checkedCount++;
    if (netCents > 0) totalCreditsCents += netCents;
    else if (netCents < 0) totalDebitsCents += Math.abs(netCents);

    const dupKey = `${rawDate.toLowerCase()}|${netCents}|${desc.toLowerCase().replace(/\s+/g, ' ').slice(0, 40)}`;
    if (rawDate && seenKeys.has(dupKey)) {
      duplicateRows.push(sheetRow);
      findings.push({ row: sheetRow, type: 'DUPLICATE_SUSPECT', detail: `Matches row ${seenKeys.get(dupKey)} (${rawDate}, ${centsToNumber(netCents).toFixed(2)})` });
    } else if (rawDate) {
      seenKeys.set(dupKey, sheetRow);
    }
    parsed.push({ sheetRow, rawDate, desc, netCents, balCents });
  }

  const withBal = parsed.filter((p) => p.balCents !== null);
  let order = 'asc';
  if (withBal.length >= 2) {
    let ascHits = 0;
    let descHits = 0;
    for (let i = 1; i < withBal.length; i++) {
      if (withBal[i - 1].balCents + withBal[i].netCents === withBal[i].balCents) ascHits++;
      if (withBal[i].balCents + withBal[i - 1].netCents === withBal[i - 1].balCents) descHits++;
    }
    if (descHits > ascHits) order = 'desc';
  }

  for (let i = 1; i < withBal.length; i++) {
    const prev = withBal[i - 1];
    const curr = withBal[i];
    if (order === 'asc') {
      const expected = prev.balCents + curr.netCents;
      if (expected !== curr.balCents) {
        mismatchRows.push(curr.sheetRow);
        findings.push({ row: curr.sheetRow, type: 'BALANCE_BREAK', detail: `Expected ${centsToNumber(expected).toFixed(2)}, got ${centsToNumber(curr.balCents).toFixed(2)}` });
      }
    } else {
      const expected = curr.balCents + prev.netCents;
      if (expected !== prev.balCents) {
        mismatchRows.push(prev.sheetRow);
        findings.push({ row: prev.sheetRow, type: 'BALANCE_BREAK', detail: `Expected ${centsToNumber(expected).toFixed(2)}, got ${centsToNumber(prev.balCents).toFixed(2)}` });
      }
    }
  }

  let openingBalance = null;
  let closingBalance = null;
  if (withBal.length >= 1) {
    const first = order === 'asc' ? withBal[0] : withBal[withBal.length - 1];
    const last = order === 'asc' ? withBal[withBal.length - 1] : withBal[0];
    openingBalance = centsToNumber(first.balCents - first.netCents);
    closingBalance = centsToNumber(last.balCents);
  }

  return {
    checkedCount,
    order,
    totalCredits: centsToNumber(totalCreditsCents),
    totalDebits: centsToNumber(totalDebitsCents),
    openingBalance,
    closingBalance,
    mismatchRows,
    duplicateRows,
    findings,
    isBalanced: mismatchRows.length === 0 && checkedCount > 0,
    parsed,
  };
}

export function generateQboFile(transactions, opts = {}) {
  const accountType = (opts.accountType || 'CHECKING').toUpperCase();
  const isCC = accountType === 'CREDITCARD';
  const intuBid = escapeQboXml(opts.intuBid || '3000', 16) || '3000';
  const currency = escapeQboXml(opts.currency || 'USD', 3) || 'USD';
  const accountId = escapeQboXml(opts.accountId || '00001234', 22) || '00001234';
  const flipSigns = Boolean(opts.flipSigns);
  const dateOrder = opts.dateOrder || 'MDY';

  const now = new Date();
  const dtServer = `${now.getUTCFullYear()}${String(now.getUTCMonth() + 1).padStart(2, '0')}${String(now.getUTCDate()).padStart(2, '0')}120000`;
  const occurrenceCounts = new Map();
  let dtStart = '99999999';
  let dtEnd = '00000000';
  let endingBalCents = 0;
  let endingBalDate = '';
  const blocks = [];

  for (const tx of transactions) {
    const ymd = normalizeDateYMD(tx.date, dateOrder);
    if (!ymd) continue;
    const d8 = ymd.replace(/-/g, '');
    if (d8 < dtStart) dtStart = d8;
    if (d8 > dtEnd) dtEnd = d8;

    const rawCents = typeof tx.cents === 'number' ? tx.cents : parseMoneyToCents(tx.amount);
    if (rawCents === null || rawCents === 0) continue;
    const cents = flipSigns ? -rawCents : rawCents;

    const rawDesc = String(tx.description || 'Transaction').trim();
    const fitKey = `${d8}|${cents}|${rawDesc.toUpperCase()}`;
    const seq = (occurrenceCounts.get(fitKey) || 0) + 1;
    occurrenceCounts.set(fitKey, seq);
    const fitid = `${d8}${fnv1aHex(fitKey)}${String(seq).padStart(2, '0')}`;

    if (typeof tx.balCents === 'number' && (!endingBalDate || d8 >= endingBalDate)) {
      endingBalDate = d8;
      endingBalCents = tx.balCents;
    }

    blocks.push([
      '<STMTTRN>',
      `<TRNTYPE>${cents >= 0 ? 'CREDIT' : 'DEBIT'}`,
      `<DTPOSTED>${d8}120000`,
      `<TRNAMT>${centsToNumber(cents).toFixed(2)}`,
      `<FITID>${fitid}`,
      `<NAME>${escapeQboXml(rawDesc, 32) || 'Transaction'}`,
      `<MEMO>${escapeQboXml(rawDesc, 255)}`,
      '</STMTTRN>',
    ].join('\r\n'));
  }

  if (blocks.length === 0) throw new Error('No valid transactions with parseable dates and non-zero amounts.');

  const acctBlock = isCC
    ? `<CCACCTFROM>\r\n<ACCTID>${accountId}\r\n</CCACCTFROM>`
    : `<BANKACCTFROM>\r\n<BANKID>021000021\r\n<ACCTID>${accountId}\r\n<ACCTTYPE>${accountType}\r\n</BANKACCTFROM>`;
  const openMsg = isCC
    ? '<CREDITCARDMSGSRSV1>\r\n<CCSTMTTRNRS>\r\n<TRNUID>1\r\n<STATUS><CODE>0<SEVERITY>INFO</STATUS>\r\n<CCSTMTRS>'
    : '<BANKMSGSRSV1>\r\n<STMTTRNRS>\r\n<TRNUID>1\r\n<STATUS><CODE>0<SEVERITY>INFO</STATUS>\r\n<STMTRS>';
  const closeMsg = isCC
    ? '</CCSTMTRS>\r\n</CCSTMTTRNRS>\r\n</CREDITCARDMSGSRSV1>'
    : '</STMTRS>\r\n</STMTTRNRS>\r\n</BANKMSGSRSV1>';

  return [
    'OFXHEADER:100', 'DATA:OFXSGML', 'VERSION:102', 'SECURITY:NONE',
    'ENCODING:USASCII', 'CHARSET:1252', 'COMPRESSION:NONE', 'OLDFILEUID:NONE', 'NEWFILEUID:NONE', '',
    '<OFX>', '<SIGNONMSGSRSV1>', '<SONRS>', '<STATUS><CODE>0<SEVERITY>INFO</STATUS>',
    `<DTSERVER>${dtServer}`, '<LANGUAGE>ENG', '<FI>', '<ORG>Bank', `<FID>${intuBid}`, '</FI>',
    `<INTU.BID>${intuBid}`, '</SONRS>', '</SIGNONMSGSRSV1>', openMsg, `<CURDEF>${currency}`,
    acctBlock, '<BANKTRANLIST>', `<DTSTART>${dtStart}120000`, `<DTEND>${dtEnd}120000`,
    blocks.join('\r\n'), '</BANKTRANLIST>', '<LEDGERBAL>',
    `<BALAMT>${centsToNumber(endingBalCents).toFixed(2)}`, `<DTASOF>${dtEnd}120000`, '</LEDGERBAL>',
    closeMsg, '</OFX>', '',
  ].join('\r\n');
}

export function generateXeroCsv(transactions, opts = {}) {
  const flipSigns = Boolean(opts.flipSigns);
  const dateOrder = opts.dateOrder || 'MDY';
  const lines = ['*Date,*Amount,Payee,Description,Reference,Check Number'];
  for (const tx of transactions) {
    const ymd = normalizeDateYMD(tx.date, dateOrder);
    if (!ymd) continue;
    const rawCents = typeof tx.cents === 'number' ? tx.cents : parseMoneyToCents(tx.amount);
    if (rawCents === null || rawCents === 0) continue;
    const cents = flipSigns ? -rawCents : rawCents;
    let desc = String(tx.description || '').replace(/[\r\n]+/g, ' ').trim();
    const chk = desc.match(/\b(?:Check|Cheque)\s*#?\s*(\d{2,8})\b/i);
    if (/^[=+\-@]/.test(desc)) desc = `'${desc}`;
    const q = `"${desc.replace(/"/g, '""')}"`;
    lines.push(`${ymd},${centsToNumber(cents).toFixed(2)},${q},${q},,${chk ? chk[1] : ''}`);
  }
  return `${lines.join('\r\n')}\r\n`;
}

export function parseMt940Text(text) {
  const lines = String(text || '').replace(/\r\n/g, '\n').split('\n');
  let openingCents = null;
  let closingCents = null;
  let currency = '';
  const rows = [];
  let current = null;

  const parseBalTag = (val) => {
    const m = val.match(/^([CD])(\d{6})([A-Z]{3})([\d,]+)$/);
    if (!m) return null;
    const cents = parseMoneyToCents(m[4]);
    if (cents === null) return null;
    return { cents: m[1] === 'D' ? -Math.abs(cents) : Math.abs(cents), currency: m[3] };
  };

  for (const rawLine of lines) {
    const line = rawLine.trim();
    if (line.startsWith(':60F:') || line.startsWith(':60M:')) {
      const parsed = parseBalTag(line.slice(5).trim());
      if (parsed && openingCents === null) { openingCents = parsed.cents; currency = parsed.currency; }
      current = null;
    } else if (line.startsWith(':62F:') || line.startsWith(':62M:')) {
      const parsed = parseBalTag(line.slice(5).trim());
      if (parsed) { closingCents = parsed.cents; if (!currency) currency = parsed.currency; }
      current = null;
    } else if (line.startsWith(':61:')) {
      const m = line.slice(4).trim().match(/^(\d{6})(?:\d{4})?(R?[CD])[A-Z]?([\d,]+)/);
      if (m) {
        const ymd = `${2000 + parseInt(m[1].slice(0, 2), 10)}-${m[1].slice(2, 4)}-${m[1].slice(4, 6)}`;
        const mag = Math.abs(parseMoneyToCents(m[3]) || 0);
        const cents = (m[2] === 'D' || m[2] === 'RC') ? -mag : mag;
        current = { date: ymd, description: '', cents, amount: centsToNumber(cents), balance: null };
        rows.push(current);
      }
    } else if (line.startsWith(':86:') && current) {
      current.description = line.slice(4).trim();
    } else if (current && !line.startsWith(':') && line !== '-' && line.length > 0) {
      current.description = `${current.description} ${line}`.trim();
    }
  }

  let running = openingCents;
  let sumCents = 0;
  for (const r of rows) {
    sumCents += r.cents;
    if (running !== null) {
      running += r.cents;
      r.balance = centsToNumber(running);
    }
  }
  const varianceCents = openingCents !== null && closingCents !== null ? openingCents + sumCents - closingCents : null;
  return {
    currency,
    openingBalance: openingCents !== null ? centsToNumber(openingCents) : null,
    closingBalance: closingCents !== null ? centsToNumber(closingCents) : null,
    variance: varianceCents !== null ? centsToNumber(varianceCents) : null,
    isBalanced: varianceCents === 0,
    rows,
  };
}

export function validateQboText(text, { requireIntuBid = false } = {}) {
  const errors = [];
  const info = {};
  const s = String(text || '');
  if (!s.toUpperCase().includes('<OFX>')) errors.push('Missing <OFX> root block.');
  if (CTRL_CHAR_RE.test(s)) errors.push('Non-printable ASCII control characters detected (QuickBooks OL-221/OL-222).');

  const mBid = s.match(/<INTU\.BID>([^\r\n<]+)/i);
  if (mBid) info.intuBid = mBid[1].trim();
  else if (requireIntuBid) errors.push('Missing <INTU.BID> under <SONRS> (QuickBooks Desktop OL-301).');

  const trns = [...s.matchAll(/<STMTTRN>([\s\S]*?)<\/STMTTRN>/gi)];
  info.transactionCount = trns.length;
  const seenFitids = new Set();
  for (let idx = 0; idx < trns.length; idx++) {
    const blk = trns[idx][1];
    const mFit = blk.match(/<FITID>([^\r\n<]+)/i);
    if (!mFit) errors.push(`Transaction #${idx + 1}: Missing <FITID>.`);
    else {
      const fid = mFit[1].trim();
      if (seenFitids.has(fid)) errors.push(`Transaction #${idx + 1}: Duplicate <FITID> '${fid}' (QuickBooks silently drops duplicates).`);
      seenFitids.add(fid);
    }
    const mName = blk.match(/<NAME>([^\r\n<]+)/i);
    if (mName) {
      const nm = mName[1].trim();
      if (RAW_AMP_RE.test(nm)) errors.push(`Transaction #${idx + 1}: Unescaped '&' in <NAME> (triggers OL-221).`);
      if (nm.length > 32) errors.push(`Transaction #${idx + 1}: <NAME> exceeds 32 chars (${nm.length}).`);
    }
  }
  return { ok: errors.length === 0, errors, info };
}

export function validateMt940Text(text) {
  const errors = [];
  const s = String(text || '');
  if (!s.includes(':20:')) errors.push('Missing SWIFT :20: reference tag.');
  if (!s.includes(':25:')) errors.push('Missing SWIFT :25: account identification tag.');
  const parsed = parseMt940Text(s);
  if (parsed.openingBalance === null) errors.push('Missing :60F:/:60M: opening balance.');
  if (parsed.closingBalance === null) errors.push('Missing :62F:/:62M: closing balance.');
  if (parsed.variance !== null && parsed.variance !== 0) {
    errors.push(`MT940 balance mismatch: variance = ${parsed.variance.toFixed(2)} ${parsed.currency}.`);
  }
  return { ok: errors.length === 0, errors, info: { currency: parsed.currency, transactionCount: parsed.rows.length, variance: parsed.variance } };
}
