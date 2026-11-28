"""
data_cleaning.py
================
PROJECT: Student Survey Data Quality Review
PURPOSE: Clean the raw dataset using justified, documented methods.

WHAT THIS FILE DOES (Beginner Explanation):
-------------------------------------------
Data cleaning is fixing the problems we discovered during validation.
Think of it like proofreading an essay and correcting mistakes.

IMPORTANT RULE: We always keep the original data unchanged.
We work on a COPY of the data. This way, we can always go back
to the original if we make a mistake.

WHAT WE DO:
  1. Load raw data  →  make a copy
  2. Remove duplicates
  3. Standardize category names
  4. Correct date formats where possible
  5. Handle missing values
  6. Flag (not delete) records with invalid ratings
  7. Save cleaned data and flagged records separately
"""

import pandas as pd
import numpy as np
import os
import re
from datetime import datetime

# ─────────────────────────────────────────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────────────────────────────────────────
BASE_DIR        = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR        = os.path.join(BASE_DIR, "data")
REPORTS_DIR     = os.path.join(BASE_DIR, "reports")
RAW_CSV         = os.path.join(DATA_DIR, "raw_student_survey.csv")
CLEANED_CSV     = os.path.join(DATA_DIR, "cleaned_student_survey.csv")
FLAGGED_CSV     = os.path.join(DATA_DIR, "rejected_or_flagged_records.csv")
DQ_REPORT_CSV   = os.path.join(REPORTS_DIR, "data_quality_report.csv")

# ─────────────────────────────────────────────────────────────────────────────
# RULES / ALLOWED VALUES
# ─────────────────────────────────────────────────────────────────────────────
VALID_DEPARTMENTS = [
    "Computer Science", "Information Science",
    "Electronics", "Mechanical", "Civil"
]
VALID_SATISFACTION = [
    "Very Satisfied", "Satisfied", "Neutral",
    "Dissatisfied", "Very Dissatisfied"
]
VALID_RATING_MIN = 1
VALID_RATING_MAX = 5
VALID_AGE_MIN    = 15
VALID_AGE_MAX    = 35
VALID_YEARS      = [1, 2, 3, 4]

# ─────────────────────────────────────────────────────────────────────────────
# CATEGORY MAPPING DICTIONARIES
# ─────────────────────────────────────────────────────────────────────────────
DEPT_MAPPING = {
    "computer science"  : "Computer Science",
    "COMPUTER SCIENCE"  : "Computer Science",
    "cs"                : "Computer Science",
    "CS"                : "Computer Science",
    "comp. sci"         : "Computer Science",
    "information science": "Information Science",
    "INFORMATION SCIENCE": "Information Science",
    "ise"               : "Information Science",
    "ISE"               : "Information Science",
    "Information science": "Information Science",
    "electronics"       : "Electronics",
    "ELECTRONICS"       : "Electronics",
    "ece"               : "Electronics",
    "ECE"               : "Electronics",
    "mechanical"        : "Mechanical",
    "MECHANICAL"        : "Mechanical",
    "mechanical "       : "Mechanical",
    "civil"             : "Civil",
    "CIVIL"             : "Civil",
}

SAT_MAPPING = {
    "very satisfied"      : "Very Satisfied",
    "VERY SATISFIED"      : "Very Satisfied",
    "very satisfied "     : "Very Satisfied",
    "satisfied"           : "Satisfied",
    "SATISFIED"           : "Satisfied",
    "satisfied "          : "Satisfied",
    "neutral"             : "Neutral",
    "NEUTRAL"             : "Neutral",
    "neutral "            : "Neutral",
    "neutal"              : "Neutral",
    "dissatisfied"        : "Dissatisfied",
    "DISSATISFIED"        : "Dissatisfied",
    "very dissatisfied"   : "Very Dissatisfied",
    "VERY DISSATISFIED"   : "Very Dissatisfied",
    "very dissatisfied "  : "Very Dissatisfied",
    "satisfd"             : "Satisfied",
}

# ─────────────────────────────────────────────────────────────────────────────
# SECTION PRINTER
# ─────────────────────────────────────────────────────────────────────────────
def section(title):
    print("\n" + "=" * 65)
    print(f"  {title}")
    print("=" * 65)


# ─────────────────────────────────────────────────────────────────────────────
# DATE STANDARDISER
# ─────────────────────────────────────────────────────────────────────────────
def standardise_date(val):
    """
    Try to convert various date formats into standard YYYY-MM-DD.
    Returns the standardised date string, or None if it cannot be parsed.

    Formats we try:
      YYYY-MM-DD  (already standard)
      DD-MM-YYYY
      MM/DD/YYYY
      YYYY.MM.DD
      DD-Mon-YYYY  (e.g. 20-Aug-2024)
    """
    if pd.isna(val):
        return np.nan  # missing stays missing

    val_str = str(val).strip()

    # Already standard
    if re.match(r'^\d{4}-\d{2}-\d{2}$', val_str):
        return val_str

    formats_to_try = [
        "%d-%m-%Y",   # 28-11-2024
        "%m/%d/%Y",   # 11/15/2024
        "%Y.%m.%d",   # 2024.07.20
        "%d-%b-%Y",   # 20-Aug-2024
    ]
    for fmt in formats_to_try:
        try:
            dt = datetime.strptime(val_str, fmt)
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            continue

    return None   # cannot parse → will be flagged


# ─────────────────────────────────────────────────────────────────────────────
# MAIN CLEANING FUNCTION
# ─────────────────────────────────────────────────────────────────────────────
def run_cleaning():
    """
    Full data cleaning pipeline. Returns cleaned_df and flagged_df.
    """

    # ── STEP 1: LOAD RAW DATA ─────────────────────────────────────────────────
    section("STEP 1: LOAD RAW DATA")
    print(f"\n  Loading: {RAW_CSV}")
    df_raw = pd.read_csv(RAW_CSV)
    original_count = len(df_raw)
    print(f"  ✓ Loaded {original_count} rows × {df_raw.shape[1]} columns")

    # ── STEP 2: CREATE A WORKING COPY ─────────────────────────────────────────
    section("STEP 2: CREATE A WORKING COPY")
    print("""
  RULE: Never modify the original dataset directly.
  We create a copy so the original file (raw_student_survey.csv)
  is always preserved. If we make an error, we can start fresh.
    """)
    df = df_raw.copy()

    # Cleaning log
    cleaning_log = {
        "original_count"      : original_count,
        "duplicates_removed"  : 0,
        "dept_standardised"   : 0,
        "sat_standardised"    : 0,
        "dates_corrected"     : 0,
        "dates_failed"        : 0,
        "missing_age_filled"  : 0,
        "missing_rating_filled": 0,
        "missing_cat_filled"  : 0,
        "missing_text_filled" : 0,
        "flagged_invalid_rating": 0,
        "flagged_invalid_age" : 0,
        "final_cleaned_count" : 0,
        "flagged_count"       : 0,
    }

    # Track flagged rows (rows that have problems we cannot safely fix)
    flagged_rows_list = []

    # ── STEP 3: REMOVE DUPLICATE RECORDS ─────────────────────────────────────
    section("STEP 3: REMOVE DUPLICATE RECORDS")
    print("""
  HOW:  df.drop_duplicates(keep='first')
        keep='first' means: keep the FIRST time we see a row,
        remove any copies that appear after it.
    """)
    before = len(df)
    df = df.drop_duplicates(keep='first')
    df.reset_index(drop=True, inplace=True)
    after  = len(df)
    removed_dups = before - after
    cleaning_log["duplicates_removed"] = removed_dups
    print(f"  Before: {before} rows")
    print(f"  After : {after} rows")
    print(f"  ✓ Removed {removed_dups} duplicate rows.")

    # ── STEP 4: STANDARDISE DEPARTMENT NAMES ─────────────────────────────────
    section("STEP 4: STANDARDISE DEPARTMENT NAMES")
    print("""
  HOW:  We use a mapping dictionary.
        dict.get(value, default) looks up the value in the dictionary.
        If found → returns the corrected name.
        If not found → keeps the original (which is probably already correct).
    """)
    def fix_dept(val):
        if pd.isna(val):
            return val
        stripped = str(val).strip()
        return DEPT_MAPPING.get(stripped, stripped)

    before_depts = df["Department"].unique().tolist()
    changed_dept_mask = df["Department"].apply(
        lambda x: not pd.isna(x) and str(x).strip() in DEPT_MAPPING
    )
    cleaning_log["dept_standardised"] = int(changed_dept_mask.sum())
    df["Department"] = df["Department"].apply(fix_dept)
    print(f"  ✓ Standardised {cleaning_log['dept_standardised']} department label(s).")
    print(f"  Remaining unique department values: {df['Department'].dropna().unique().tolist()}")

    # ── STEP 5: STANDARDISE SATISFACTION LABELS ───────────────────────────────
    section("STEP 5: STANDARDISE SATISFACTION LABELS")
    def fix_sat(val):
        if pd.isna(val):
            return val
        stripped = str(val).strip()
        # Try exact match first, then lowercase match
        return SAT_MAPPING.get(stripped, SAT_MAPPING.get(stripped.lower(), stripped))

    changed_sat_mask = df["Satisfaction_Level"].apply(
        lambda x: not pd.isna(x) and (
            str(x).strip() in SAT_MAPPING or
            str(x).strip().lower() in SAT_MAPPING
        )
    )
    cleaning_log["sat_standardised"] = int(changed_sat_mask.sum())
    df["Satisfaction_Level"] = df["Satisfaction_Level"].apply(fix_sat)
    print(f"  ✓ Standardised {cleaning_log['sat_standardised']} satisfaction label(s).")
    print(f"  Remaining unique satisfaction values: {df['Satisfaction_Level'].dropna().unique().tolist()}")

    # ── STEP 6: STANDARDISE DATE FORMATS ─────────────────────────────────────
    section("STEP 6: STANDARDISE DATE FORMATS")
    print("""
  HOW:  We try to parse each date using multiple known formats.
        If successful → convert to YYYY-MM-DD.
        If completely unparseable → mark as None (we will flag this).
    """)
    dates_corrected = 0
    dates_failed    = 0

    new_dates = []
    for idx, val in enumerate(df["Response_Date"]):
        result = standardise_date(val)
        if result is None:
            dates_failed += 1
            new_dates.append(None)
        else:
            # Check if the original was non-standard (and not NaN)
            if not pd.isna(val) and str(val).strip() != result:
                dates_corrected += 1
            new_dates.append(result)

    df["Response_Date"] = new_dates
    cleaning_log["dates_corrected"] = dates_corrected
    cleaning_log["dates_failed"]    = dates_failed
    print(f"  ✓ Date formats corrected : {dates_corrected}")
    print(f"  ✗ Unparseable dates      : {dates_failed}  (will be flagged)")

    # ── STEP 7: HANDLE MISSING VALUES ────────────────────────────────────────
    section("STEP 7: HANDLE MISSING VALUES")
    print("""
  STRATEGY:
    Age, Ratings   → fill with column MEDIAN
                     (median is the middle value; it is not affected by outliers)
    Gender, Dept,
    Year, Sat      → fill with column MODE
                     (mode = most frequent value)
    Course_Feedback → fill with 'Not Provided'
    Response_Date  → leave missing (we cannot invent a date)
    """)

    # Numerical columns → fill with median
    # We only use the VALID values to calculate median (ignore out-of-range)
    for col in ["Age"]:
        valid_vals = pd.to_numeric(df[col], errors="coerce")
        valid_vals = valid_vals[(valid_vals >= VALID_AGE_MIN) & (valid_vals <= VALID_AGE_MAX)]
        median_val = valid_vals.median()
        filled = df[col].isna().sum()
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(median_val)
        cleaning_log["missing_age_filled"] += int(filled)
        print(f"  Age : filled {filled} missing value(s) with median = {median_val}")

    for col in ["Teaching_Rating", "Campus_Facilities_Rating"]:
        valid_vals = pd.to_numeric(df[col], errors="coerce")
        valid_vals = valid_vals[(valid_vals >= VALID_RATING_MIN) & (valid_vals <= VALID_RATING_MAX)]
        median_val = valid_vals.median()
        filled = df[col].isna().sum()
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(median_val)
        cleaning_log["missing_rating_filled"] += int(filled)
        print(f"  {col}: filled {filled} missing value(s) with median = {median_val}")

    # Categorical columns → fill with mode
    for col in ["Gender", "Department", "Year_of_Study", "Satisfaction_Level"]:
        mode_val = df[col].dropna().mode()
        if len(mode_val) > 0:
            mode_val = mode_val[0]
            filled = df[col].isna().sum()
            df[col] = df[col].fillna(mode_val)
            cleaning_log["missing_cat_filled"] += int(filled)
            print(f"  {col}: filled {filled} missing value(s) with mode = '{mode_val}'")

    # Text column → fill with placeholder
    filled = df["Course_Feedback"].isna().sum()
    df["Course_Feedback"] = df["Course_Feedback"].fillna("Not Provided")
    cleaning_log["missing_text_filled"] = int(filled)
    print(f"  Course_Feedback: filled {filled} with 'Not Provided'")

    print(f"\n  Missing values remaining (Response_Date): {df['Response_Date'].isna().sum()}")

    # ── STEP 8: FLAG INVALID RATING VALUES ────────────────────────────────────
    section("STEP 8: FLAG INVALID RATING VALUES")
    print("""
  WHAT ARE INVALID RATINGS?
  Ratings must be 1 to 5. Values like 0, -1, 6, 99 are invalid.

  WHY NOT JUST FIX THEM?
  We CANNOT know what the student actually meant to rate.
  Did they mean 1? Or 5? We don't know.
  So we FLAG them (mark them separately) instead of guessing.

  WHAT IS FLAGGING?
  We add a column "Data_Issue_Flag" with a note explaining the problem.
  Then we move these rows to a separate file: rejected_or_flagged_records.csv
    """)

    df["Teaching_Rating"]           = pd.to_numeric(df["Teaching_Rating"], errors="coerce")
    df["Campus_Facilities_Rating"]  = pd.to_numeric(df["Campus_Facilities_Rating"], errors="coerce")
    df["Age"]                       = pd.to_numeric(df["Age"], errors="coerce")

    df["Data_Issue_Flag"] = ""  # start empty

    # Flag invalid Teaching_Rating
    tr_invalid = (
        (df["Teaching_Rating"] < VALID_RATING_MIN) |
        (df["Teaching_Rating"] > VALID_RATING_MAX)
    )
    df.loc[tr_invalid, "Data_Issue_Flag"] += "Invalid Teaching_Rating; "
    cleaning_log["flagged_invalid_rating"] += int(tr_invalid.sum())

    # Flag invalid Campus_Facilities_Rating
    cfr_invalid = (
        (df["Campus_Facilities_Rating"] < VALID_RATING_MIN) |
        (df["Campus_Facilities_Rating"] > VALID_RATING_MAX)
    )
    df.loc[cfr_invalid, "Data_Issue_Flag"] += "Invalid Campus_Facilities_Rating; "
    cleaning_log["flagged_invalid_rating"] += int(cfr_invalid.sum())

    # Flag invalid Age
    age_invalid = (
        (df["Age"] < VALID_AGE_MIN) |
        (df["Age"] > VALID_AGE_MAX)
    )
    df.loc[age_invalid, "Data_Issue_Flag"] += "Invalid Age; "
    cleaning_log["flagged_invalid_age"] += int(age_invalid.sum())

    # Flag unparseable dates
    date_bad_mask = df["Response_Date"].isna() & df_raw.loc[
        df_raw.index[:len(df)], "Response_Date"
    ].notna().values[:len(df)]
    # simpler: flag rows where Response_Date is now None but wasn't originally missing
    # We'll use a tracking approach
    for idx in df.index:
        orig_val = df_raw["Response_Date"].iloc[idx] if idx < len(df_raw) else None
        if df["Response_Date"].iloc[idx] is None and not pd.isna(orig_val):
            df.loc[idx, "Data_Issue_Flag"] += "Unparseable date; "

    # Trim trailing spaces in flags
    df["Data_Issue_Flag"] = df["Data_Issue_Flag"].str.strip().str.rstrip(";")

    print(f"  ✓ Flagged rows with invalid Teaching_Rating    : {tr_invalid.sum()}")
    print(f"  ✓ Flagged rows with invalid Campus Rating      : {cfr_invalid.sum()}")
    print(f"  ✓ Flagged rows with invalid Age                : {age_invalid.sum()}")

    # ── STEP 9: SEPARATE FLAGGED AND CLEANED RECORDS ──────────────────────────
    section("STEP 9: SEPARATE CLEANED VS FLAGGED RECORDS")

    flagged_mask     = df["Data_Issue_Flag"] != ""
    df_flagged       = df[flagged_mask].copy()
    df_cleaned       = df[~flagged_mask].copy()

    # Remove the flag column from the main cleaned dataset (it's empty there anyway)
    df_cleaned       = df_cleaned.drop(columns=["Data_Issue_Flag"])

    cleaning_log["flagged_count"]       = len(df_flagged)
    cleaning_log["final_cleaned_count"] = len(df_cleaned)

    print(f"  Total rows after duplicate removal : {len(df)}")
    print(f"  Rows with issues flagged           : {len(df_flagged)}")
    print(f"  Clean rows (ready for analysis)    : {len(df_cleaned)}")

    # ── STEP 10: SAVE FILES ───────────────────────────────────────────────────
    section("STEP 10: SAVE OUTPUT FILES")

    # Cleaned data
    df_cleaned.to_csv(CLEANED_CSV, index=False)
    print(f"  ✓ Cleaned dataset saved  : {CLEANED_CSV}")
    print(f"    Shape: {df_cleaned.shape}")

    # Flagged data
    df_flagged.to_csv(FLAGGED_CSV, index=False)
    print(f"  ✓ Flagged records saved  : {FLAGGED_CSV}")
    print(f"    Shape: {df_flagged.shape}")

    # ── STEP 11: GENERATE DATA QUALITY REPORT (CSV) ───────────────────────────
    section("STEP 11: GENERATE DATA QUALITY REPORT (CSV)")

    total_missing_original = df_raw.isnull().sum().sum()
    report_data = {
        "Metric"      : [
            "Original Record Count",
            "Duplicate Records Found",
            "Duplicate Records Removed",
            "Missing Cells (Original)",
            "Missing Age Filled",
            "Missing Rating Cells Filled",
            "Missing Category Cells Filled",
            "Missing Text Cells Filled",
            "Dept Labels Standardised",
            "Sat Labels Standardised",
            "Date Formats Corrected",
            "Dates Unparseable (Flagged)",
            "Records with Invalid Ratings (Flagged)",
            "Records with Invalid Age (Flagged)",
            "Final Cleaned Record Count",
            "Total Flagged/Rejected Records",
        ],
        "Value"       : [
            cleaning_log["original_count"],
            cleaning_log["duplicates_removed"],
            cleaning_log["duplicates_removed"],
            total_missing_original,
            cleaning_log["missing_age_filled"],
            cleaning_log["missing_rating_filled"],
            cleaning_log["missing_cat_filled"],
            cleaning_log["missing_text_filled"],
            cleaning_log["dept_standardised"],
            cleaning_log["sat_standardised"],
            cleaning_log["dates_corrected"],
            cleaning_log["dates_failed"],
            cleaning_log["flagged_invalid_rating"],
            cleaning_log["flagged_invalid_age"],
            cleaning_log["final_cleaned_count"],
            cleaning_log["flagged_count"],
        ],
        "Notes"       : [
            "Synthetic dataset, 150 rows",
            "Exact row duplicates",
            "Kept first occurrence",
            "Blank cells across all columns",
            "Filled with column median",
            "Filled with column median",
            "Filled with column mode",
            "Filled with 'Not Provided'",
            "Using documented mapping dict",
            "Using documented mapping dict",
            "Converted to YYYY-MM-DD",
            "Could not determine correct date",
            "Values outside 1-5 range",
            "Values outside 15-35 range",
            "Records ready for analysis",
            "Saved to rejected_or_flagged_records.csv",
        ]
    }
    report_df = pd.DataFrame(report_data)
    report_df.to_csv(DQ_REPORT_CSV, index=False)
    print(f"  ✓ Data quality report saved: {DQ_REPORT_CSV}")

    # ── STEP 12: PRINT FINAL SUMMARY ──────────────────────────────────────────
    section("CLEANING COMPLETE — FINAL SUMMARY")
    print(f"""
  Original records        : {cleaning_log['original_count']}
  Duplicates removed      : {cleaning_log['duplicates_removed']}
  Missing values handled  : {cleaning_log['missing_age_filled'] + cleaning_log['missing_rating_filled'] + cleaning_log['missing_cat_filled'] + cleaning_log['missing_text_filled']} cells
  Categories standardised : {cleaning_log['dept_standardised'] + cleaning_log['sat_standardised']} labels
  Dates corrected         : {cleaning_log['dates_corrected']}
  ─────────────────────────────────────────────
  Cleaned records         : {cleaning_log['final_cleaned_count']}
  Flagged records         : {cleaning_log['flagged_count']}
    """)

    return df_cleaned, df_flagged, cleaning_log


# ─────────────────────────────────────────────────────────────────────────────
# RUN
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    cleaned, flagged, log = run_cleaning()
    print("✓ Cleaning complete.")

    # Quick verification
    print("\nVerifying cleaned data has no unresolved invalid ratings...")
    tr  = pd.to_numeric(cleaned["Teaching_Rating"], errors="coerce")
    cfr = pd.to_numeric(cleaned["Campus_Facilities_Rating"], errors="coerce")
    bad = ((tr < 1) | (tr > 5) | (cfr < 1) | (cfr > 5)).sum()
    print(f"  Invalid ratings remaining in cleaned dataset: {bad}")

    print("\nMissing values in cleaned dataset:")
    print(cleaned.isnull().sum().to_string())
