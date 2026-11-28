"""
data_understanding.py
=====================
PROJECT: Student Survey Data Quality Review
PURPOSE: Explore and understand the raw dataset before any cleaning.

WHAT THIS FILE DOES (Beginner Explanation):
-------------------------------------------
Before fixing any data, a data analyst first "understands" the data.
This is called Exploratory Data Analysis (EDA).
Think of it like reading the instructions before assembling furniture.

We answer questions like:
  - How many rows and columns do we have?
  - What type of data is in each column?
  - Are there any obvious missing values?
  - What are the unique values in each column?
"""

# ─────────────────────────────────────────────────────────────────────────────
# IMPORT TOOLS
# ─────────────────────────────────────────────────────────────────────────────
import pandas as pd
import numpy as np
import os
import sys

# ─────────────────────────────────────────────────────────────────────────────
# HELPER: Pretty section printer
# ─────────────────────────────────────────────────────────────────────────────
def section(title):
    print("\n" + "=" * 65)
    print(f"  {title}")
    print("=" * 65)

def subsection(title):
    print(f"\n--- {title} ---")

# ─────────────────────────────────────────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────────────────────────────────────────
BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR    = os.path.join(BASE_DIR, "data")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
RAW_CSV     = os.path.join(DATA_DIR, "raw_student_survey.csv")


def run_data_understanding():
    """
    Loads the raw CSV and performs a comprehensive data understanding pass.
    Returns a dict of key observations for use in reports.
    """

    # ── LOAD THE DATASET ─────────────────────────────────────────────────────
    section("STEP 1: LOADING THE DATASET")
    # pd.read_csv() reads a CSV file into a pandas DataFrame.
    # A DataFrame is like an Excel table in Python.
    print(f"\n  Loading file: {RAW_CSV}")
    df = pd.read_csv(RAW_CSV)
    print(f"  ✓ Dataset loaded successfully.")

    # ── FIRST 5 ROWS ─────────────────────────────────────────────────────────
    section("STEP 2: FIRST 5 ROWS  (df.head())")
    print("""
  WHY: The first few rows give us a quick look at what the data looks like.
  It is like opening the first page of a book.
    """)
    print(df.head().to_string())

    # ── LAST 5 ROWS ──────────────────────────────────────────────────────────
    section("STEP 3: LAST 5 ROWS  (df.tail())")
    print("""
  WHY: The last few rows help us check if data at the end looks normal,
  or if there are any trailing blank rows.
    """)
    print(df.tail().to_string())

    # ── SHAPE ────────────────────────────────────────────────────────────────
    section("STEP 4: DATASET SHAPE  (df.shape)")
    print("""
  WHY: Shape tells us (number of rows, number of columns).
  Rows = student responses. Columns = pieces of information per student.
    """)
    rows, cols = df.shape
    print(f"  Shape: {rows} rows × {cols} columns")

    # ── COLUMN NAMES ─────────────────────────────────────────────────────────
    section("STEP 5: COLUMN NAMES  (df.columns)")
    print("""
  WHY: Column names tell us what information is stored in each column.
    """)
    for i, col in enumerate(df.columns, 1):
        print(f"  {i:>2}. {col}")

    # ── DATA TYPES ───────────────────────────────────────────────────────────
    section("STEP 6: DATA TYPES  (df.dtypes)")
    print("""
  WHY: Data types tell Python how to treat each column.
       'object' = text   |   'float64' = decimal numbers
       'int64'  = whole numbers

  IMPORTANT: If a number column shows 'object', something is wrong.
  Example: If Age contains "twenty" instead of 20, Python calls it 'object'.
    """)
    print(df.dtypes.to_string())

    # ── MISSING VALUES ───────────────────────────────────────────────────────
    section("STEP 7: MISSING VALUES  (df.isnull().sum())")
    print("""
  WHY: Missing values (NaN = Not a Number) mean the student left that
  question blank. We need to know which columns have missing data.
    """)
    missing = df.isnull().sum()
    missing_pct = (df.isnull().sum() / len(df) * 100).round(2)
    missing_df = pd.DataFrame({
        "Missing Count": missing,
        "Missing %"    : missing_pct
    })
    print(missing_df.to_string())
    total_missing = missing.sum()
    print(f"\n  Total missing cells: {total_missing}")

    # ── BASIC STATISTICS ─────────────────────────────────────────────────────
    section("STEP 8: BASIC STATISTICS  (df.describe())")
    print("""
  WHY: Statistics give us a quick overview of numerical columns.
       count  = how many non-missing values
       mean   = average
       std    = how spread out the values are
       min    = smallest value
       max    = largest value
       25/50/75% = quartiles (spread of middle values)

  TIP: Look at min and max for ratings — they should be 1 to 5.
       If you see 0, 6, or 99, that is an invalid value!
    """)
    print(df.describe().to_string())

    # ── UNIQUE VALUES IN CATEGORICAL COLUMNS ─────────────────────────────────
    section("STEP 9: UNIQUE VALUES IN CATEGORICAL COLUMNS")
    print("""
  WHY: For category columns, we want to see all unique values.
  This helps us spot inconsistent labels like 'CS' vs 'Computer Science'.
    """)
    categorical_cols = ["Gender", "Department", "Year_of_Study",
                        "Satisfaction_Level", "Course_Feedback"]
    observations = {}

    for col in categorical_cols:
        if col in df.columns:
            unique_vals = df[col].dropna().unique()
            subsection(f"{col}  ({len(unique_vals)} unique values)")
            for v in sorted([str(x) for x in unique_vals]):
                count = (df[col] == v).sum()
                print(f"    '{v}'  → {count} records")

    # ── DUPLICATE CHECK ───────────────────────────────────────────────────────
    section("STEP 10: DUPLICATE RECORDS CHECK")
    print("""
  WHY: Duplicate rows mean the same student appears more than once.
  This inflates our count and skews analysis.
    """)
    dup_count = df.duplicated().sum()
    print(f"  Number of fully duplicated rows: {dup_count}")
    if dup_count > 0:
        print("\n  Duplicate rows (first occurrence):")
        print(df[df.duplicated(keep='first')].to_string())

    # ── SAVE OVERVIEW REPORT ──────────────────────────────────────────────────
    section("STEP 11: SAVING DATA OVERVIEW REPORT")
    report_lines = [
        "STUDENT SURVEY — DATA UNDERSTANDING REPORT",
        "=" * 65,
        f"Generated on    : {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"Source file     : raw_student_survey.csv",
        f"Dataset shape   : {rows} rows × {cols} columns",
        "",
        "COLUMN DATA TYPES:",
        df.dtypes.to_string(),
        "",
        "MISSING VALUES:",
        missing_df.to_string(),
        f"\nTotal missing cells: {total_missing}",
        "",
        "BASIC STATISTICS:",
        df.describe().to_string(),
        "",
        f"DUPLICATE ROWS: {dup_count}",
        "",
        "UNIQUE VALUES IN CATEGORICAL COLUMNS:",
    ]
    for col in categorical_cols:
        if col in df.columns:
            unique_vals = df[col].dropna().unique()
            report_lines.append(f"\n  {col}: {list(unique_vals)}")

    report_path = os.path.join(REPORTS_DIR, "data_overview_report.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))
    print(f"\n  ✓ Report saved: {report_path}")

    # ── RETURN KEY METRICS ────────────────────────────────────────────────────
    return {
        "rows"         : rows,
        "cols"         : cols,
        "total_missing": total_missing,
        "missing_by_col": missing.to_dict(),
        "duplicates"   : dup_count,
        "dtypes"       : df.dtypes.to_dict()
    }


# ─────────────────────────────────────────────────────────────────────────────
# RUN
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    metrics = run_data_understanding()
    print("\n✓ Data Understanding complete.")
