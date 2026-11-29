# Technische Specificatie Nederland & België: SWIFT MT940 (`.sta`) voor Exact Online, Moneybird & Yuki

> **Doelgroep / Scope**: Technische veldspecificatie en lokale validator voor boekhouders, administratiekantoren en ontwikkelaars in **Nederland en België (Vlaanderen)** voor bankafschriften van **ING, Rabobank, ABN AMRO, SNS, Knab, Bunq, KBC, Belfius, Wise en PayPal** naar **Exact Online, Moneybird, SnelStart, Twinfield en Yuki**.

---

## 1. De 5 meest voorkomende MT940-importfouten in Exact Online & Moneybird

1. **Verwisselingsfout tussen `Af` (`D` = Debit) en `Bij` (`C` = Credit)**: Nederlandse PDF-afschriften tonen vaak aparte kolommen `Af` en `Bij` zonder minteken. In SWIFT MT940 tag `:61:` moet elke regel strikt voorzien zijn van `D` (afschrijving) of `C` (bijschrijving), anders worden alle bedragen omgekeerd geboekt.
2. **Komma als decimaalteken in MT940 (`1250,45`)**: Zowel `:60F:` (beginsaldo), `:61:` (mutatie) als `:62F:` (eindsaldo) vereisen een komma als decimaalscheidingsteken zonder duizendtallenpunten.
3. **Sluitende cent-voor-cent saldocontrole (Integer-cent rekenkunde)**:
   $$\text{Beginsaldo } (:60\text{F}:) + \sum \text{Bij } (:61:\text{ C}) - \sum \text{Af } (:61:\text{ D}) = \text{Eindsaldo } (:62\text{F}:)$$
   Exact Online en Moneybird weigeren MT940-bestanden (of markeren het dagboek als ongebalanceerd) zodra er €0,01 verschil optreedt.
4. **Verplichte blok-tags per dagboek/maand**: Elk MT940-blok vereist `:20:` (referentie), `:25:` (IBAN), `:28C:` (volgnummer), `:60F:`, `:61:`/`:86:` en `:62F:`.
5. **CSV-formule-injectie (CWE-1236) & PayPal/Wise transactiekosten**: Split `Gross / Fee / Net` apart zodat btw-vrije betaalkosten volledig als aftrekbare kosten worden geboekt.

---

## 2. Lokale offline validatie met `bank-statement-spec` (MIT, 0 dependencies)

Controleer MT940 (`.sta` / `.mt940`) of boekhoud-CSV bestanden lokaal voordat u ze in Exact Online of Moneybird importeert:

```bash
# Python (PyPI)
pip install bank-statement-spec
bank-statement-spec --format mt940 examples/sample_swiss_mt940.sta

# Node.js (npm) — direct uitvoerbaar
npx bank-statement-spec examples/sample_swiss_mt940.sta
```

---

## 3. Direct in de browser zonder installatie (0-byte upload & vluchtig RAM)

- **Gratis MT940 (`.sta`) Viewer & Excel CSV-converter (100 % lokaal in JS, 0 byte upload)** : https://stmtverify.com/tools/mt940-to-excel
- **Gratis lokale boekhoudbestand-validator (MT940 / QBO / Xero / DATEV / FEC)** : https://stmtverify.com/tools/accounting-file-validator
- **ING, Rabobank, ABN AMRO & KBC PDF-bankafschrift -> Exact Online MT940 & Excel (zonder abonnement, RAM-verwerking)** : https://stmtverify.com/lp/nl-mt940-exact-bank-pdf
- **Bonnetjes & facturen in bulk naar Excel + A4 4-op-1 PDF** : https://stmtverify.com/receipts/
