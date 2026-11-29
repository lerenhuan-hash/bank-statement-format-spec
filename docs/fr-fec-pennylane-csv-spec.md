# Spécification Technique Bancaire France & Belgique : CSV FEC / Pennylane / Indy (`Relevé Bancaire PDF -> Excel & CSV`)

> **Public cible / Scope** : Spécification technique de formatage et de validation pour experts-comptables, indépendants et développeurs (France, Belgique, Suisse romande) exportant des relevés bancaires (**Crédit Agricole, BNP Paribas, Société Générale, BoursoBank, LCL, Qonto, Shine, Revolut, Wise**) vers **Pennylane, Indy, Tiime, Sage, Cegid** ou au format **FEC (DGFiP)**.

---

## 1. Les 5 pièges techniques des exports bancaires français (`CSV` / `FEC`)

1. **Séparateur point-virgule (`;`) vs virgule (`,`)** : En comptabilité française et sous Excel FR, la virgule est le séparateur décimal (`1420,50`). Un CSV séparé par des virgules casse instantanément les colonnes. Le délimiteur standard est le **point-virgule `;`** (ou tabulation pour le FEC DGFiP).
2. **Encodage UTF-8 avec BOM (`0xEF 0xBB 0xBF`)** : Sans BOM, Excel sur Windows corrompt tous les libellés accentués (`Crédit`, `Prélèvement`, `Virement reçu`, `Impôts`).
3. **Dates françaises (`JJ/MM/AAAA`) vs ambiguïté anglo-saxonne (`MM/DD/YYYY`)** : Les dates de valeur et d'opération (`04/03/2026` = 4 mars, et non 3 avril) doivent rester strictement cohérentes sur l'ensemble du fichier.
4. **Séparation Débit / Crédit et preuve mathématique au centime près** :
   $$\text{Ancien Solde} + \sum \text{Crédits} - \sum \text{Débits} = \text{Nouveau Solde}$$
   Le calcul doit utiliser des **entiers en centimes** (ou `Decimal`), jamais des flottants IEEE-754.
5. **Protection contre l'injection de formules CSV (CWE-1236)** : Tout libellé bancaire commençant par `=`, `+`, `-` ou `@` doit être neutralisé avant ouverture dans Excel.

---

## 2. Validation locale hors ligne avec `bank-statement-spec` (Licence MIT, 0 dépendance)

Validez vos fichiers `.csv` FEC/Pennylane ou `.sta` MT940 localement en ligne de commande avant l'import comptable :

```bash
# Python (PyPI)
pip install bank-statement-spec
bank-statement-spec --format fec examples/sample_fr_fec.csv

# Node.js (npm) — exécution directe sans installation
npx bank-statement-spec examples/sample_fr_fec.csv
```

---

## 3. Outils Web sans installation ni stockage serveur (RAM volatile)

- **Validateur gratuit 100 % navigateur (0 octet envoyé au serveur)** : https://stmtverify.com/tools/accounting-file-validator
- **Convertir un relevé bancaire PDF (Crédit Agricole, BNP, BoursoBank, Wise) en Excel & CSV FEC/Pennylane (sans abonnement)** : https://stmtverify.com/lp/credit-agricole-pdf-excel
- **Notes de frais & justificatifs (photos de reçus / factures PDF -> Excel + PDF A4 4-en-1 imprimable)** : https://stmtverify.com/receipts/lp/notes-de-frais-photo-excel-pdf-a4
