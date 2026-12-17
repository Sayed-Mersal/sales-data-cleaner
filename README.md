# Sales Data Cleaner

A Python portfolio project for data engineering: take a messy sales file and turn it into a clean, analysis-ready file.

## What it does

- Removes duplicate orders and rows with no Order ID
- Standardises dates to `YYYY-MM-DD`
- Cleans product names, prices (`$12.50` → `12.50`), and quantities
- Removes negative / zero quantities and bad dates
- Fills missing discounts with `0`
- Adds `Revenue = Quantity * Price * (1 - Discount)`
- Saves a clean CSV (or Excel) ready for Power BI / Tableau

## Files

- `clean_sales.py` — the cleaner
- `sales_messy.csv` — sample messy input (14 rows)
- `sales_clean.csv` — output after running the script
- `sales_clean.xlsx` — same output as Excel

## How to run

```bash
pip install pandas openpyxl
python clean_sales.py
```

That reads `sales_messy.csv` and writes `sales_clean.csv`.

Custom files:

```bash
python clean_sales.py my_sales.csv my_clean.xlsx
```

## Sample result

From 14 messy rows, the script keeps 9 clean rows and reports what it removed:

- 2 rows removed: 1 duplicate Order ID (1001) + 1 missing Order ID
- 1 row removed: bad date (2025-13-01)
- 2 rows removed: invalid quantity (a -2 quantity and a 0 quantity)
- Total revenue in the clean file: **$239.20**

Run it yourself to see the exact summary printed in the terminal.

## Skills shown

Python, pandas, data cleaning, ETL, data validation, date parsing, Excel/CSV output.
