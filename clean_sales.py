"""
Sales Data Cleaner — Portfolio Project 1
=========================================
Reads a messy sales file, cleans it, and saves a tidy file ready for
Power BI / Tableau / Excel analysis.

Run:
    python clean_sales.py
    python clean_sales.py sales_messy.csv
    python clean_sales.py input.csv output.xlsx

What it cleans:
- duplicate orders (same Order ID kept once)
- messy dates -> YYYY-MM-DD
- messy product names -> trimmed, title case
- prices like "$12.50" -> 12.50
- negative / zero quantities -> removed and counted
- missing discounts -> 0
- adds Revenue = Quantity * Price * (1 - Discount)
"""

import sys
from pathlib import Path

import pandas as pd


def clean_sales(input_path, output_path=None):
    input_path = Path(input_path)
    if output_path is None:
        output_path = input_path.parent / "sales_clean.csv"
    else:
        output_path = Path(output_path)

    df = pd.read_csv(input_path)
    rows_in = len(df)
    summary = {}

    # 1. Normalise column names
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    # 2. Drop rows with no Order ID, then drop duplicate Order IDs
    before = len(df)
    df = df.dropna(subset=["order_id"])
    df["order_id"] = df["order_id"].astype(float).astype(int).astype(str)
    df = df.drop_duplicates(subset=["order_id"], keep="first")
    summary["rows_missing_order_id_or_duplicate"] = before - len(df)

    # 3. Clean product names
    if "product" in df.columns:
        df["product"] = (
            df["product"].astype(str).str.strip().str.title()
        )

    # 4. Parse dates in mixed formats -> YYYY-MM-DD
    # Try strict formats in order, so 2025-13-01 stays invalid
    # (month 13) while 05/01/2025 is read as 5 Jan (day-first).
    def _parse_date(value):
        value = str(value).strip()
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%b %d %Y", "%d %b %Y", "%Y/%m/%d"):
            try:
                return pd.to_datetime(value, format=fmt)
            except (ValueError, TypeError):
                continue
        return pd.NaT

    if "date" in df.columns:
        df["date"] = df["date"].apply(_parse_date)
        before = len(df)
        df = df.dropna(subset=["date"])
        summary["rows_bad_date"] = before - len(df)
        df["date"] = df["date"].dt.strftime("%Y-%m-%d")

    # 5. Clean numbers: Price may contain $ and commas
    for col in ["quantity", "price", "discount"]:
        if col in df.columns:
            df[col] = (
                df[col].astype(str)
                .str.replace("$", "", regex=False)
                .str.replace(",", "", regex=False)
                .str.strip()
            )
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # 6. Remove invalid quantities (negative, zero, or missing)
    before = len(df)
    df = df.dropna(subset=["quantity", "price"])
    df = df[df["quantity"] > 0]
    summary["rows_invalid_quantity_or_price"] = before - len(df)

    # 7. Discount: missing -> 0, clip to 0–0.9
    if "discount" in df.columns:
        df["discount"] = df["discount"].fillna(0).clip(0, 0.9)
    else:
        df["discount"] = 0

    # 8. Add Revenue
    df["revenue"] = (df["quantity"] * df["price"] * (1 - df["discount"])).round(2)
    df["price"] = df["price"].round(2)
    df["quantity"] = df["quantity"].astype(int)

    # 9. Sort and save
    df = df.sort_values(["date", "order_id"]).reset_index(drop=True)
    if output_path.suffix.lower() in (".xlsx", ".xls"):
        df.to_excel(output_path, index=False)
    else:
        df.to_csv(output_path, index=False)

    summary["rows_in"] = rows_in
    summary["rows_out"] = len(df)
    summary["total_revenue"] = round(float(df["revenue"].sum()), 2)
    summary["output"] = str(output_path)
    return df, summary


if __name__ == "__main__":
    inp = sys.argv[1] if len(sys.argv) > 1 else "sales_messy.csv"
    out = sys.argv[2] if len(sys.argv) > 2 else "sales_clean.csv"
    cleaned, report = clean_sales(inp, out)
    print("Sales Data Cleaner")
    print(f"  Rows in:  {report['rows_in']}")
    print(f"  Rows out: {report['rows_out']}")
    print(f"  Removed duplicates / missing Order ID: {report['rows_missing_order_id_or_duplicate']}")
    print(f"  Removed bad dates: {report['rows_bad_date']}")
    print(f"  Removed invalid quantity/price: {report['rows_invalid_quantity_or_price']}")
    print(f"  Total revenue: ${report['total_revenue']:.2f}")
    print(f"  Saved to: {report['output']}")
