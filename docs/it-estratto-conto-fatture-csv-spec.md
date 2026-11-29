# Specifica Tecnica Estratti Conto Italia: CSV Contabile, Excel e Controllo Saldi (`Fatture in Cloud / TeamSystem`)

> **Destinatari / Scope**: Specifica tecnica e validatore locale per commercialisti, studi contabili, partite IVA e sviluppatori in **Italia** (Intesa Sanpaolo, UniCredit, Fineco, Banco BPM, BPER, Poste Italiane, Revolut, Wise, PayPal) per esportare estratti conto PDF e scontrini/ricevute verso **Excel, Fatture in Cloud, TeamSystem, Zucchetti e Xero**.

---

## 1. I 5 errori tecnici più comuni nell'importazione di estratti conto italiani

1. **Separatore decimale e migliaia (`1.245,50` vs `1,245.50`)**: Gli estratti conto PDF di Intesa Sanpaolo, UniCredit e Fineco usano il punto per le migliaia e la virgola per i decimali. Una conversione non normalizzata trasforma gli importi in testo o altera i centesimi.
2. **Separatore CSV (`;`) e codifica UTF-8 BOM**: Excel in italiano apre correttamente i CSV con delimitatore `;` e **UTF-8 BOM** (`0xEF 0xBB 0xBF`), preservando lettere accentate (`Bonifico`, `Addebito`, `Città`, `Società`).
3. **Date `GG/MM/AAAA` invertite**: I parser progettati per gli Stati Uniti scambiano giorno e mese (`04/07/2026` -> 7 aprile invece del 4 luglio).
4. **Verifica matematica esatta al centesimo (senza `float`)**:
   $$\text{Saldo Iniziale} + \sum \text{Entrate (Avere)} - \sum \text{Uscite (Dare)} = \text{Saldo Finale}$$
   Ogni elaborazione contabile deve dimostrare `scarto = 0,00` con aritmetica intera in centesimi (`Decimal`), evitando arrotondamenti floating-point.
5. **Protezione da CSV Formula Injection (CWE-1236)** e separazione **Gross / Fee / Net** per commissioni PayPal e Wise.

---

## 2. Validazione locale offline con `bank-statement-spec` (MIT, 0 dipendenze)

```bash
# Python (PyPI)
pip install bank-statement-spec
bank-statement-spec percorso/estratto.csv

# Node.js (npm) — esecuzione diretta
npx bank-statement-spec percorso/estratto.qbo
```

---

## 3. Strumenti gratuiti nel browser e conversione in RAM volatile (senza registrazione)

- **Validatore gratuito 100 % nel browser (0 byte inviati al server)** : https://stmtverify.com/tools/accounting-file-validator
- **Convertire estratti conto PDF (Intesa Sanpaolo, UniCredit, Fineco, Wise, PayPal) in Excel & CSV verificati al centesimo (senza abbonamento)** : https://stmtverify.com/lp/it-estratto-conto-pdf-excel
- **Scontrini, ricevute e note spese in lotto -> Excel verificato + PDF A4 (4 ricevute per pagina)** : https://stmtverify.com/receipts/lp/scontrini-ricevute-excel-nota-spese-a4
