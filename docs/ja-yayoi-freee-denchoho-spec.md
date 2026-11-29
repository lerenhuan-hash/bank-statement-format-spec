# 日本の会計ソフト向け銀行明細・領収書データ技術仕様（弥生会計・freee・マネーフォワード・電帳法）

> **対象 / Scope**: 三菱UFJ銀行（MUFG）・三井住友銀行（SMBC）・みずほ銀行・楽天銀行・住信SBIネット銀行および Wise / PayPal / 海外SaaS英語領収書PDFを、**弥生会計・freee・マネーフォワード クラウド会計**へエラーなく取り込むためのCSVフォーマット技術仕様とローカル検証手順です。

---

## 1. 弥生会計・freee・マネーフォワードCSV取り込みで頻発する5つの仕様エラー

1. **全角数字・全角カンマの混入（`１２，４５０`）**: 日本の銀行PDFやOCR出力には全角数字（Unicode `U+FF10`–`U+FF19`）や円記号 `￥`（`U+FFE5`）、Unicodeマイナス `−`（`U+2212`）が混入し、会計ソフトの金額パースが静かに失敗します。必ず半角ASCII数字と半角マイナス `-` へ正規化します。
2. **和暦日付（`R8.11.29` / `令和8年11月29日`）**: 弥生会計・freeeの汎用CSVインポートでは `YYYY/MM/DD`（または `YYYY-MM-DD`）の西暦統一が最も安全です。
3. **UTF-8 BOM の欠落によるExcel文字化け**: Shift_JIS 以外のUTF-8 CSVは先頭に BOM（`0xEF 0xBB 0xBF`）を付与しないと、Windows版Excelで開いた瞬間に摘要欄の日本語が文字化けします。
4. **CWE-1236 数式インジェクション**: 海外カード明細やPayPal摘要の先頭に `=`, `+`, `-`, `@` が来ると、Excelやスプレッドシートが数式として誤評価します。
5. **1円単位の残高連続性（期首残高＋入金−出金＝期末残高）と小計検算**:
   - 銀行・カード明細：$\text{期首残高} + \sum \text{入金} - \sum \text{出金} = \text{期末残高}$（浮動小数点 `float` 禁止・厳密整数/Decimal演算）
   - 領収書・インボイス：$\text{小計} + \text{消費税} = \text{合計金額}$
   - 電子帳簿保存法（電子取引）：PDF原本ファイル名と「取引年月日・取引金額・取引先」の3項目索引CSVを1対1で紐づけて保存します。

---

## 2. ゼロ依存 MIT CLI（`bank-statement-spec`）によるローカル事前検証

会計ソフトへアップロードする前に、ローカル環境だけでCSV仕様エラーを検出できます（外部通信なし）：

```bash
# Python (PyPI)
pip install bank-statement-spec
bank-statement-spec --format yayoi examples/sample_jp_yayoi.csv

# Node.js (npm) — インストール不要でそのまま実行
npx bank-statement-spec examples/sample_jp_yayoi.csv
```

### 自動検証項目
- 全角数字（`０-９`）および不正金額文字列の検出
- 日付形式（`YYYY/MM/DD`）の妥当性チェック
- CWE-1236 Excel数式インジェクション検査
- Wise・PayPal等の外貨明細における Gross / Fee / Net 整数検算

---

## 3. インストール不要のブラウザ検証・PDF一括変換ツール（揮発RAM処理・登録不要）

- **無料ブラウザ内CSV/MT940/QBOバリデーター（0バイト送信・ローカルJS完結）**：https://stmtverify.com/tools/accounting-file-validator
- **銀行・クレカ・Wise・PayPal PDF明細 -> 弥生会計・freee CSV/Excel（1円検算証明付き）**：https://stmtverify.com/lp/yayoi-bank-pdf-csv
- **確定申告・インボイス対応 領収書写真＆海外SaaS PDF -> Excel索引＋A4四面台紙PDF**：https://stmtverify.com/receipts/lp/ryoshusho-photo-excel-keihi-seisan-a4
