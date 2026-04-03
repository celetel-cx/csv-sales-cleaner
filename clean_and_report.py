#!/usr/bin/env python3
"""
CSV Data Cleanup + Sales Report Generator
==========================================
Takes a messy sales CSV and produces:
  1. A cleaned CSV with standardized formatting
  2. A summary report with key metrics
  3. An ASCII bar chart visualization

Usage:
    python clean_and_report.py sales_data.csv [--output-dir ./output]

Author: Paperclip Engineer Agent
"""

import csv
import os
import re
import sys
import argparse
from datetime import datetime
from collections import defaultdict


# ---------------------------------------------------------------------------
# Cleaning helpers
# ---------------------------------------------------------------------------

def normalize_money(value: str) -> float | None:
    """Strip currency symbols and commas, return float or None."""
    cleaned = re.sub(r"[^\d.\-]", "", value.strip())
    try:
        return round(float(cleaned), 2)
    except ValueError:
        return None


def normalize_date(value: str) -> str | None:
    """Try a handful of common date formats, return ISO-8601 or None."""
    formats = [
        "%m/%d/%Y", "%m-%d-%Y", "%d/%m/%Y",
        "%Y-%m-%d", "%B %d, %Y", "%b %d, %Y",
    ]
    for fmt in formats:
        try:
            return datetime.strptime(value.strip(), fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def normalize_email(value: str) -> str:
    return value.strip().lower()


def normalize_name(value: str) -> str:
    return " ".join(word.capitalize() for word in value.strip().split())


# ---------------------------------------------------------------------------
# Core processing
# ---------------------------------------------------------------------------

EXPECTED_COLUMNS = ["date", "customer", "email", "product", "amount", "region"]


def clean_row(row: dict) -> tuple[dict | None, list[str]]:
    """
    Validate and clean a single row.
    Returns (cleaned_row, warnings).  Returns (None, warnings) if the row is invalid.
    """
    warnings = []
    cleaned = {}

    # Date
    date_raw = row.get("date", "").strip()
    date_clean = normalize_date(date_raw)
    if not date_clean:
        warnings.append(f"Invalid date: '{date_raw}'")
        return None, warnings
    cleaned["date"] = date_clean

    # Customer name
    name_raw = row.get("customer", "").strip()
    if not name_raw:
        warnings.append("Missing customer name")
        return None, warnings
    cleaned["customer"] = normalize_name(name_raw)

    # Email
    email_raw = row.get("email", "").strip()
    if email_raw and re.match(r"[^@]+@[^@]+\.[^@]+", email_raw):
        cleaned["email"] = normalize_email(email_raw)
    else:
        warnings.append(f"Invalid or missing email: '{email_raw}'")
        cleaned["email"] = ""

    # Product
    product_raw = row.get("product", "").strip()
    cleaned["product"] = product_raw.title() if product_raw else "Unknown"

    # Amount
    amount_raw = row.get("amount", "").strip()
    amount = normalize_money(amount_raw)
    if amount is None or amount < 0:
        warnings.append(f"Invalid amount: '{amount_raw}'")
        return None, warnings
    cleaned["amount"] = amount

    # Region
    region_raw = row.get("region", "").strip()
    cleaned["region"] = region_raw.upper() if region_raw else "UNKNOWN"

    return cleaned, warnings


def process_csv(input_path: str) -> tuple[list[dict], list[dict], list[str]]:
    """
    Read input CSV, clean every row.
    Returns (clean_rows, skipped_rows, all_warnings).
    """
    clean_rows = []
    skipped_rows = []
    all_warnings = []

    with open(input_path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)

        # Normalize header names to lowercase, strip whitespace
        if reader.fieldnames is None:
            raise ValueError("CSV appears to be empty or has no header row.")

        reader.fieldnames = [f.strip().lower() for f in reader.fieldnames]

        missing = [c for c in EXPECTED_COLUMNS if c not in reader.fieldnames]
        if missing:
            raise ValueError(
                f"CSV is missing required columns: {missing}\n"
                f"Found columns: {reader.fieldnames}"
            )

        for i, row in enumerate(reader, start=2):  # row 1 = header
            cleaned, warnings = clean_row(row)
            for w in warnings:
                all_warnings.append(f"Row {i}: {w}")

            if cleaned:
                clean_rows.append(cleaned)
            else:
                skipped_rows.append({"row": i, "data": dict(row), "warnings": warnings})

    return clean_rows, skipped_rows, all_warnings


# ---------------------------------------------------------------------------
# Reporting & visualization
# ---------------------------------------------------------------------------

def build_summary(rows: list[dict]) -> dict:
    total_revenue = sum(r["amount"] for r in rows)
    by_region = defaultdict(float)
    by_product = defaultdict(float)
    by_month = defaultdict(float)

    for r in rows:
        by_region[r["region"]] += r["amount"]
        by_product[r["product"]] += r["amount"]
        month = r["date"][:7]  # YYYY-MM
        by_month[month] += r["amount"]

    return {
        "total_revenue": total_revenue,
        "total_transactions": len(rows),
        "avg_transaction": total_revenue / len(rows) if rows else 0,
        "by_region": dict(sorted(by_region.items(), key=lambda x: -x[1])),
        "by_product": dict(sorted(by_product.items(), key=lambda x: -x[1])),
        "by_month": dict(sorted(by_month.items())),
    }


def ascii_bar(value: float, max_value: float, width: int = 30) -> str:
    filled = int(round(value / max_value * width)) if max_value else 0
    return "█" * filled + "░" * (width - filled)


def print_report(summary: dict, skipped: int, warnings: list[str]) -> str:
    lines = []
    lines.append("=" * 60)
    lines.append("  SALES DATA REPORT")
    lines.append(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append("=" * 60)

    lines.append(f"\n{'OVERVIEW':}")
    lines.append(f"  Total Revenue       : ${summary['total_revenue']:>12,.2f}")
    lines.append(f"  Total Transactions  : {summary['total_transactions']:>12,}")
    lines.append(f"  Avg Transaction     : ${summary['avg_transaction']:>12,.2f}")
    lines.append(f"  Rows Skipped        : {skipped:>12,}")

    # Revenue by region
    lines.append("\nREVENUE BY REGION")
    max_r = max(summary["by_region"].values(), default=1)
    for region, amt in summary["by_region"].items():
        bar = ascii_bar(amt, max_r)
        lines.append(f"  {region:<10} {bar}  ${amt:>10,.2f}")

    # Revenue by product
    lines.append("\nREVENUE BY PRODUCT")
    max_p = max(summary["by_product"].values(), default=1)
    for product, amt in list(summary["by_product"].items())[:10]:  # top 10
        bar = ascii_bar(amt, max_p)
        lines.append(f"  {product:<16} {bar}  ${amt:>10,.2f}")

    # Monthly trend
    lines.append("\nMONTHLY TREND")
    max_m = max(summary["by_month"].values(), default=1)
    for month, amt in summary["by_month"].items():
        bar = ascii_bar(amt, max_m, width=25)
        lines.append(f"  {month}  {bar}  ${amt:>10,.2f}")

    if warnings:
        lines.append(f"\nWARNINGS ({len(warnings)} total — first 10 shown)")
        for w in warnings[:10]:
            lines.append(f"  ⚠  {w}")

    lines.append("\n" + "=" * 60)
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Output writers
# ---------------------------------------------------------------------------

def write_clean_csv(rows: list[dict], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=EXPECTED_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def write_report(text: str, path: str) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Clean a messy sales CSV and generate a summary report."
    )
    parser.add_argument("input", help="Path to the raw sales CSV file")
    parser.add_argument(
        "--output-dir", default="./output", help="Directory for cleaned CSV and report"
    )
    args = parser.parse_args()

    if not os.path.isfile(args.input):
        print(f"Error: file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    os.makedirs(args.output_dir, exist_ok=True)

    print(f"Processing: {args.input}")
    clean_rows, skipped_rows, warnings = process_csv(args.input)

    summary = build_summary(clean_rows)
    report_text = print_report(summary, len(skipped_rows), warnings)

    # Print to terminal
    print(report_text)

    # Write files
    clean_csv_path = os.path.join(args.output_dir, "sales_clean.csv")
    report_path = os.path.join(args.output_dir, "report.txt")
    write_clean_csv(clean_rows, clean_csv_path)
    write_report(report_text, report_path)

    print(f"\nOutputs written to: {args.output_dir}/")
    print(f"  ✔  {clean_csv_path}")
    print(f"  ✔  {report_path}")
    print(f"\nRows cleaned: {len(clean_rows)}  |  Rows skipped: {len(skipped_rows)}")


if __name__ == "__main__":
    main()
