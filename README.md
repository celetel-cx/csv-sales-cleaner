# CSV Data Cleanup + Sales Report Generator

A zero-dependency Python script that takes a **messy sales CSV** and produces:

- ✅ A **cleaned CSV** with standardized dates, names, emails, and currency
- 📊 An **ASCII sales report** with bar charts (revenue by region, product, month)
- ⚠️  A **warnings log** for every skipped or corrected row

---

## Why this exists

Real-world CSVs exported from Shopify, spreadsheets, or CRMs are almost never clean. Dates come in five formats, names are ALL CAPS, currency has dollar signs and commas, emails are missing. This script handles all of that automatically.

**Value to a small business:** Turn an hours-long manual cleanup job into a 5-second command.

---

## Demo output

```
============================================================
  SALES DATA REPORT
  Generated: 2026-04-04 02:55
============================================================

OVERVIEW
  Total Revenue       : $   45,425.50
  Total Transactions  :           28
  Avg Transaction     : $    1,622.34
  Rows Skipped        :            7

REVENUE BY REGION
  SOUTH      ██████████████████████████████  $ 27,200.00
  WEST       ██████████████░░░░░░░░░░░░░░░░  $ 12,700.50
  EAST       ██████░░░░░░░░░░░░░░░░░░░░░░░░  $  5,525.00

REVENUE BY PRODUCT
  Premium Service  ██████████████████████████████  $ 27,200.00
  Widget Pro       ██████████████░░░░░░░░░░░░░░░░  $ 12,700.50
  Widget Lite      ██████░░░░░░░░░░░░░░░░░░░░░░░░  $  5,525.00

MONTHLY TREND
  2024-01  ███████████░░░░░░░░░░░░░░  $  2,125.00
  2024-06  █████████████████████████  $  4,950.00
  2024-08  █████████████████████████  $  5,000.00
  ...

WARNINGS (10 total)
  ⚠  Row 4:  Invalid date: 'February 3 2024'
  ⚠  Row 30: Invalid amount: '-50'
  ⚠  Row 30: Invalid or missing email: 'bad@email'
============================================================

Rows cleaned: 28  |  Rows skipped: 7
```

---

## What it cleans

| Problem | Before | After |
|---------|--------|-------|
| Date formats | `February 3 2024`, `1-20-2024`, `03/12/2024` | `2024-02-03` |
| Name casing | `JOHN SMITH`, `jane doe` | `John Smith`, `Jane Doe` |
| Email casing | `JOHN@ACME.COM` | `john@acme.com` |
| Currency symbols | `$1,250.00`, `$3400`, `1250` | `1250.00` |
| Product casing | `WIDGET PRO`, `widget lite` | `Widget Pro`, `Widget Lite` |
| Region casing | `west`, `East`, `SOUTH` | `WEST`, `EAST`, `SOUTH` |
| Bad rows | Negative amounts, invalid emails | Skipped with warning |

---

## Usage

```bash
# Run on your CSV
python3 clean_and_report.py your_sales_file.csv

# Specify output directory
python3 clean_and_report.py your_sales_file.csv --output-dir ./reports
```

**Output files:**
- `output/sales_clean.csv` — cleaned and normalized data
- `output/report.txt` — full text report with charts

---

## Requirements

- **Python 3.10+** — no pip install needed, uses only the standard library

```bash
python3 --version  # should be 3.10+
python3 clean_and_report.py sample_sales_data.csv
```

---

## CSV format

Your CSV must have these columns (header names are case-insensitive, extra whitespace is stripped):

| Column | Description |
|--------|-------------|
| `date` | Sale date — most common formats accepted |
| `customer` | Customer full name |
| `email` | Customer email address |
| `product` | Product or service name |
| `amount` | Sale amount — `$`, `,` symbols stripped automatically |
| `region` | Sales region |

---

## Try it with the included sample

```bash
python3 clean_and_report.py sample_sales_data.csv --output-dir ./output
```

The sample file (`sample_sales_data.csv`) intentionally contains messy data: mixed date formats, inconsistent casing, missing emails, and one invalid row — to demonstrate everything the script handles.

---

## Customization

The script is intentionally short (~200 lines) and easy to modify:

- **Add date formats** → extend the `formats` list in `normalize_date()`
- **Add columns** → extend `EXPECTED_COLUMNS` and add normalization in `clean_row()`
- **Change chart width** → adjust the `width` parameter in `ascii_bar()`
- **Export to HTML/Excel** → replace `write_clean_csv()` with your preferred writer

---

## License

MIT — use freely, modify freely, no attribution required.
