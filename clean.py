"""
ISM2411 Lab 14 — Clean a Messy Sales CSV
Author: Giovanni Manco

Self-Assessment:
1. Most ambiguous cleaning decision (drop vs. fill vs. flag) and what additional info I'd want:
   Deciding whether to drop, fill, or flag rows with missing or unusual values is most ambiguous when a record is partially usable—for example, whether to drop a row or flag it for review. Before making that call on real data, I'd check business rules with stakeholders or upstream data owners to see what fields are strictly required versus optional.

2. Why my comments explain "why" rather than just "what":
   My comments explain the reasoning behind each choice—such as dropping rows missing essential identifiers, using errors="coerce" for mixed/invalid dates, stripping currency symbols before converting to float, and keeping negative revenue as returns—so someone unfamiliar with the dataset understands the logic rather than just the code.

3. Most surprising thing noticed after running .describe():
   Running .describe() and inspecting the values highlights how much messy formatting, outlier/placeholder values (like 9999 in quantity_sold), and return rows (negative revenue) can sit inside a dataset that looks straightforward at first glance.
"""

import pandas as pd

# Exercise 1: Load messy_sales.csv and inspect structure and missing values before making edits.
df = pd.read_csv("data/messy_sales.csv")
print("=== Exercise 1: info() and isnull().sum() ===")
print(df.info())
print("\nMissing values per column:")
print(df.isnull().sum())

"""
Data Quality Issues Observed (Exercise 1):
- Dates and numeric columns may have mixed types/formats or missing values that prevent clean calculations until inspected and typed properly.
- Currency formatting (such as '$' and ',') or placeholder/return values can affect numeric parsing and summary statistics.
"""

# Exercise 2: Normalize column names to snake_case in one step for consistent column access.
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_", regex=False)
print("\n=== Exercise 2: Standardized columns ===")
print(df.columns.tolist())

# Exercise 3: Drop rows missing essential order identifiers/dates so incomplete records don't corrupt analysis.
shape_before_drop = df.shape
df = df.dropna(subset=["order_id", "order_date"])

# Fill numeric columns with small missing counts using the mean to keep sample size without distorting overall scale.
for col in df.select_dtypes(include="number").columns:
    if 0 < df[col].isnull().sum() < len(df) * 0.1:
        df[col] = df[col].fillna(df[col].mean())

print("\n=== Exercise 3: Shape before and after dropping essential rows ===")
print("Before:", shape_before_drop, "| After:", df.shape)
print("Remaining nulls:\n", df.isnull().sum())

# Exercise 4: Convert order_date to datetime with errors="coerce" so unparseable dates become NaT instead of crashing.
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
nat_count = df["order_date"].isna().sum()
print("\n=== Exercise 4: NaT count and cleaned dtypes ===")
print("Number of NaT values in order_date:", nat_count)

# Strip currency symbols and commas before converting unit_price to float so both standard prices and returns parse cleanly.
df["unit_price"] = (
    df["unit_price"]
    .astype(str)
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .str.strip()
    .astype(float)
)

df["quantity_sold"] = df["quantity_sold"].astype(int)

# Compute revenue (rounded to 2 decimals) for downstream analysis; negative values represent returns.
df["revenue"] = (df["unit_price"] * df["quantity_sold"]).round(2)
print(df.dtypes)

# Exercise 5: Check for duplicate rows and remove them if any exist.
dup_count = df.duplicated().sum()
print("\n=== Exercise 5: Duplicate check ===")
print("Duplicate rows found:", dup_count)
if dup_count > 0:
    df = df.drop_duplicates()
print("Shape after deduplication:", df.shape)

# Exercise 6: Print summary statistics to spot suspicious values, outliers, or skewed distributions.
print("\n=== Exercise 6: Summary statistics (.describe()) ===")
print(df.describe(include="all"))

"""
Suspicious Statistics & Business Explanations (Exercise 6):
- A quantity_sold of 9999 looks like a manual data-entry placeholder rather than a real order quantity, so we drop those rows.
- Negative revenue values represent customer returns/refunds rather than corrupted entries, so we keep them.
"""
# Drop placeholder quantity_sold == 9999 rows because 9,999 is a placeholder rather than a legitimate order quantity.
df = df[df["quantity_sold"] != 9999]
print("\nShape after removing quantity_sold == 9999 placeholders:", df.shape)

# Exercise 7: Export cleaned data without the row index, then verify reload types with and without parse_dates.
df.to_csv("data/clean_sales.csv", index=False)
print("\n=== Exercise 7: Saved data/clean_sales.csv ===")

reloaded_no_dates = pd.read_csv("data/clean_sales.csv")
print("\nReloaded without parse_dates:")
print(reloaded_no_dates.info())

reloaded_with_dates = pd.read_csv("data/clean_sales.csv", parse_dates=["order_date"])
print("\nReloaded with parse_dates=['order_date']:")
print(reloaded_with_dates.info())
