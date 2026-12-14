# Retail Sales and Inventory Analysis

HCL Placement Training – Capstone Project 2 (Python, Pandas, SQLite, Matplotlib).

A small retail analysis tool that loads product and sales data from CSV/JSON, validates it,
stores it in SQLite, and produces sales summaries, charts and low-stock alerts.

## Features
- **Product / Sale** records as dataclasses (`src/retail/models.py`)
- Load from **CSV and JSON** with per-record validation (product ID, price, quantity, date, discount)
- Malformed rows are **rejected and logged** to `output/processing.log` (the run continues)
- **SQLite** storage, product **search** and **update** (price / stock)
- **Pandas** analysis: total sales, revenue by product / category, monthly revenue
  (months with no sales show 0), top-selling items
- **Low-stock alerts** for a user-defined reorder level + CSV export
- **Matplotlib** charts: monthly revenue and top products
- Optional enhancements done: **discount calculation**, **supplier details**, **low-stock CSV export**

## Setup (VS Code)
1. Open this folder in VS Code (`File > Open Folder`). Install the recommended Python extension when prompted.
2. Open a terminal (`Ctrl+``) and create a virtual environment:
   ```
   python -m venv .venv
   .venv\Scripts\activate        (Windows)      source .venv/bin/activate   (macOS/Linux)
   pip install -r requirements.txt
   ```
3. Select the interpreter: `Ctrl+Shift+P` > *Python: Select Interpreter* > `.venv`.

## Run
- **Interactive menu:** `python main.py`  (or press F5 and choose *Retail: interactive menu*)
- **Full report, no menu:** `python main.py --report --reorder-level 20`
- **Run tests:** `python -m unittest discover -s tests -v` (or use the VS Code Testing panel)
- **Regenerate sample data:** `python scripts/generate_sample_data.py`

Menu: 1 load data · 2 search product · 3 update product · 4 report · 5 low-stock alerts · 6 charts · 7 export low-stock CSV · 0 exit.

## Project layout
```
main.py                     entry point (menu + --report mode)
src/retail/                 models, validation, loader, database, analysis, charts, report, logger
data/                       products.csv, sales.csv, sales.json  (include deliberate bad rows)
tests/                      28 unittest cases
scripts/generate_sample_data.py
output/                     sample results: report, charts, low_stock.csv, retail.db, processing.log
.vscode/                    settings, launch configs, extension recommendations
```
SQLite schema: `products(product_id PK, name, category, price, stock, supplier)` and
`sales(sale_id PK, product_id FK, quantity, sale_date, discount_pct)` – created automatically in `output/retail.db`
(see `SCHEMA` in `src/retail/database.py`). Delete `output/retail.db` to rebuild from the data files.

## Assignment test cases covered
| Case | Where handled | Result |
|---|---|---|
| Unknown product ID | `validate_sale` | Row rejected, logged (S9001 / P999) |
| Negative quantity | `parse_quantity` | Rejected (S9002) |
| Invalid date | `parse_date` | Rejected (S9003) |
| Duplicate product | `load_products` | Second P003 rejected |
| Missing price | `parse_price` | P013 rejected |
| No sales for a month | `monthly_revenue` | April 2025 shown as 0 |
| Extra | duplicate sale ID, discount >100, non-numeric stock, malformed JSON, missing file, empty file | tested in `tests/` |

## Sample results (from `data/`)
155 valid transactions, 504 units, revenue 96,740.50; best seller by units: Biscuits Family Pack;
5 products at or below reorder level 20. Full text in `output/sales_inventory_report.txt`.

## Submission checklist
- [x] Application code and sample product/sales files – `src/`, `data/`
- [x] SQLite database – `output/retail.db` (created by the app)
- [x] Sales and inventory report – `output/sales_inventory_report.txt`, `output/*.png`
- [x] Test cases, log file – `tests/`, `output/processing.log`
- [ ] Screenshots – run the app in VS Code and capture the menu, search and report screens

## How it works (viva notes)
- Validation raises `ValidationError`; loaders catch it per record so one bad row never stops a load.
- Revenue = quantity × price × (1 − discount% / 100).
- Monthly revenue reindexes to a complete month range so gaps appear as 0 instead of being skipped.
- `INSERT OR IGNORE` + primary keys give a second line of defence against duplicates in SQLite.
