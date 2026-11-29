# German & Swiss Bank Statement Technical Specification: DATEV EXTF & SWIFT MT940 (`Kontoauszug PDF -> DATEV / Bexio`)

> **Zielgruppe / Scope**: Technische Feldspezifikation für Buchhalter, Steuerberater und Entwickler im DACH-Raum (**Deutschland, Schweiz, Österreich**), die Kontoauszüge (Sparkasse, Volksbank/Raiffeisenbank, Commerzbank, DKB, N26, UBS, PostFinance, Raiffeisen CH, Erste Bank) in **DATEV EXTF (`.csv`)** oder **SWIFT MT940 (`.sta`)** für **DATEV Unternehmen online, Lexoffice, sevDesk, Bexio und Abacus** validieren oder konvertieren.

---

## 1. Warum DATEV-EXTF- und MT940-Importe stillschweigend fehlschlagen

### 1.1 DATEV EXTF (`.csv`) — Die 5 häufigsten technischen Importfehler
1. **Dezimalkomma vs. Punkt**: DATEV erwartet strikt das deutsche Dezimalkomma (`4820,50`) ohne Tausenderpunkt und als **positiver Betrag** in Spalte `Umsatz (ohne Soll/Haben-Kz)`. Ein Minuszeichen (`-4820.50`) führt sofort zum Importabbruch.
2. **Pflichtspalte `Soll/Haben-Kennzeichen`**: Jede Zeile muss exakt `S` (Soll / Belastung) oder `H` (Haben / Gutschrift) enthalten.
3. **Semikolon-Trennzeichen & EXTF-Metazeile**: Zeile 1 muss mit `EXTF;700;21;Buchungsstapel;...` beginnen; Zeile 2 enthält die Spaltenköpfe; Trennzeichen ist zwingend `;` (UTF-8 BOM oder Windows-1252 / CP1252).
4. **Datumsformat `Belegdatum` (`TTMM`)**: Vierstellig ohne Trennzeichen (`0310` für 3. Oktober, `3112` für 31. Dezember) — `YYYY-MM-DD` oder `TT.MM.JJJJ` wird in klassischen EXTF-Profilen abgelehnt.
5. **Buchungstext-Limit & CWE-1236-Schutz**: Maximal **60 Zeichen** in `Buchungstext`; führende `=`, `+`, `-`, `@` im Verwendungszweck müssen gegen Excel-Formelinjektion neutralisiert werden.

### 1.2 Schweizer & Österreichisches SWIFT MT940 (`.sta`) für Bexio / Abacus
1. **Schweizer Apostroph-Tausendertrennzeichen (`CHF 12'450.50`)**: Viele PDF-Konverter übernehmen `12'450.50` als Text statt Dezimalzahl. Im MT940-Standard `:61:` und `:60F:`/`:62F:` muss das Komma als Dezimaltrenner stehen (`12450,50`, keine Apostrophe).
2. **Cent-genauer Saldenbeweis (Integer-Cent-Arithmetik)**:
   $$\text{Anfangssaldo } (:60\text{F}:) + \sum \text{Gutschriften } (:61:\text{ C}) - \sum \text{Belastungen } (:61:\text{ D}) = \text{Endsaldo } (:62\text{F}:)$$
   Weicht die Summe auch nur um **0,01 EUR / CHF** ab, lehnen Bexio, Abacus und DATEV die Datei ab oder erzeugen Phantomdifferenzen.

---

## 2. Lokale Offline-Validierung mit `bank-statement-spec` (MIT, 0 Abhängigkeiten)

Prüfen Sie exportierte DATEV-EXTF- oder MT940-Dateien **vor** dem Hochladen in DATEV / Bexio lokal im Terminal — ohne Daten ins Internet zu senden:

```bash
# Python (PyPI)
pip install bank-statement-spec
bank-statement-spec --format datev examples/sample_de_datev_extf.csv
bank-statement-spec --format mt940 examples/sample_swiss_mt940.sta

# Node.js (npm) — ohne Installation direkt ausführbar
npx bank-statement-spec examples/sample_swiss_mt940.sta
```

### Prüfumfang der CLI
- **DATEV EXTF**: Validiert `EXTF`-Header, Semikolon-Spaltenstruktur, deutsche Komma-Beträge, strikte `S`/`H`-Kennzeichen, `TTMM`-Belegdatum und `<= 60`-Zeichen-Buchungstext.
- **SWIFT MT940 (`.sta`)**: Prüft Pflicht-Tags (`:20:`, `:25:`, `:60F:`, `:62F:`), mehrteilige Kontoauszugsblöcke und exakte `Decimal`-Cent-Abstimmung auf `0,00` Differenz.

---

## 3. Direkt im Browser ohne Installation (0-Byte-Upload & RAM-Verarbeitung)

- **Kostenloser Browser-Validator (100 % lokal in JS, 0 Byte Upload)**: https://stmtverify.com/tools/accounting-file-validator
- **SWIFT MT940 (`.sta`) Viewer & Excel-CSV-Konverter (lokal, kostenlos)**: https://stmtverify.com/tools/mt940-to-excel
- **Sparkasse, Volksbank & Commerzbank PDF-Kontoauszug -> DATEV EXTF & Excel (flüchtiger RAM, ohne Abo)**: https://stmtverify.com/lp/sparkasse-pdf-in-datev
- **Schweiz (UBS, PostFinance, Raiffeisen CHF) PDF -> Bexio MT940 `.sta` & Excel**: https://stmtverify.com/lp/swiss-bexio-mt940-pdf
- **Belege & Kassenbons (GoBD / Reisekosten) stapelweise in Excel + A4-4er-Belegblatt-PDF**: https://stmtverify.com/receipts/
