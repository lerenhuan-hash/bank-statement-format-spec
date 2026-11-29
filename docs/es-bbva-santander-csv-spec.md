# Especificación Técnica de Extractos Bancarios (España y Latinoamérica): CSV Contable, Excel y Control de Saldos

> **Alcance / Scope**: Referencia técnica para gestorías, asesores fiscales, autónomos y desarrolladores en **España y Latinoamérica** (BBVA, Banco Santander, CaixaBank, Banco Sabadell, ING, Revolut, Wise, PayPal) que convierten o validan extractos bancarios PDF y tickets de gastos para **Excel, Holded, Sage, Contasol, A3, Xero o QuickBooks**.

---

## 1. Los 5 errores técnicos más frecuentes al importar extractos bancarios en español

1. **Formato numérico europeo vs. anglosajón (`1.245,50` vs. `1,245.50`)**: En extractos de BBVA, Santander o CaixaBank el punto separa miles y la coma separa decimales. Abrir o importar sin normalizar convierte importes en texto o multiplica cifras por 100.
2. **Separador de columnas (`;` vs `,`) y UTF-8 BOM**: En Excel configurado en español, el separador por defecto es `;` y es imprescindible incluir **UTF-8 BOM** para preservar acentos y la letra `ñ` (`Transferencia nómina`, `Comisión`, `Año`).
3. **Confusión de fechas (`DD/MM/AAAA` vs `MM/DD/AAAA`)**: El formato `06/04/2026` (6 de abril) se invierte silenciosamente al pasar por herramientas diseñadas solo para EE. UU.
4. **Verificación matemática exacta al céntimo (sin `float`)**:
   $$\text{Saldo Inicial} + \sum \text{Abonos} - \sum \text{Cargos} = \text{Saldo Final}$$
   Toda conversión profesional debe validar `diferencia = 0,00` en enteros de céntimo (o `Decimal`) antes de entregar el Excel a gestoría o cuadrar el Modelo 303 / IVA.
5. **Inyección de fórmulas Excel (CWE-1236)** y **comisiones separadas (Gross / Fee / Net)** en PayPal y Wise para no perder gastos deducibles de pasarela.

---

## 2. Validación local sin dependencias con `bank-statement-spec` (MIT)

Comprueba archivos `.csv`, `.qbo`, `.ofx` o `MT940` en local sin subir datos bancarios a ningún servidor:

```bash
# Python (PyPI)
pip install bank-statement-spec
bank-statement-spec ruta/al/extracto.csv

# Node.js (npm) — ejecución directa
npx bank-statement-spec ruta/al/extracto.qbo
```

---

## 3. Herramientas gratuitas en navegador y conversión en RAM volátil (sin registro)

- **Validador local 100 % en navegador (0 bytes subidos)** : https://stmtverify.com/tools/accounting-file-validator
- **Convertir extractos PDF de BBVA, Santander, CaixaBank, Wise y PayPal a Excel/CSV con prueba matemática `0,00` (sin suscripción)** : https://stmtverify.com/lp/bbva-extracto-pdf-excel
- **Tickets de gastos y facturas en lote -> Excel verificado + PDF A4 (4 tickets por hoja)** : https://stmtverify.com/receipts/
