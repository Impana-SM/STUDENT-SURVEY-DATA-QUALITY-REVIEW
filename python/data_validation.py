"""
data_validation.py
==================
PROJECT: Student Survey Data Quality Review
PURPOSE: Five-check data validation process.

WHAT THIS FILE DOES (Beginner Explanation):
-------------------------------------------
Validation means checking if data follows the rules.
Think of it like a quality inspector at a factory checking every product.

We perform FIVE checks:
  CHECK 1 → Missing Values
  CHECK 2 → Duplicate Records
  CHECK 3 → Category Consistency
  CHECK 4 → Data Type and Format
  CHECK 5 → Valid Value and Range
"""

import pandas as pd
import numpy as np
import os
import re
from datetime import datetime

# ─────────────────────────────────────────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────────────────────────────────────────
BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR    = os.path.join(BASE_DIR, "data")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
RAW_CSV     = os.path.join(DATA_DIR, "raw_student_survey.csv")

# ─────────────────────────────────────────────────────────────────────────────
# ALLOWED VALUES (the "rules")
# ─────────────────────────────────────────────────────────────────────────────
VALID_DEPARTMENTS = [
    "Computer Science",
    "Information Science",
    "Electronics",
    "Mechanical",
    "Civil"
]
VALID_SATISFACTION = [
    "Very Satisfied",
    "Satisfied",
    "Neutral",
    "Dissatisfied",
    "Very Dissatisfied"
]
VALID_GENDERS       = ["Male", "Female", "Other"]
VALID_YEARS         = [1, 2, 3, 4]
VALID_RATING_MIN    = 1
VALID_RATING_MAX    = 5
VALID_AGE_MIN       = 15
VALID_AGE_MAX       = 35

def section(title, check_num=None):
    num = f"CHECK {check_num}: " if check_num else ""
    print("\n" + "=" * 65)
    print(f"  {num}{title}")
    print("=" * 65)


def run_validation(df=None):
    """
    Runs all five validation checks on the raw dataset.
    Returns a validation_results dict used by cleaning and reporting scripts.
    """
    if df is None:
        print(f"\nLoading dataset: {RAW_CSV}")
        df = pd.read_csv(RAW_CSV)
        print(f"  Loaded {len(df)} rows × {len(df.columns)} columns")

    validation_results = {}

    # ═══════════════════════════════════════════════════════════════════════
    # CHECK 1: MISSING VALUES
    # ═══════════════════════════════════════════════════════════════════════
    section("MISSING VALUES", 1)
    print("""
  WHAT ARE MISSING VALUES?
  ------------------------
  A missing value means no data was recorded for that cell.
  In Python, missing values appear as NaN (Not a Number).
  In Excel, they appear as blank cells.

  WHY IT MATTERS:
  If we calculate the average Teaching_Rating and some ratings are missing,
  our average will be based on fewer students — possibly misleading.

  HOW TO HANDLE:
  - For ratings/numbers → fill with the column median (middle value)
  - For categories      → fill with the most common value (mode)
  - For text feedback   → fill with "Not Provided"
  - For Response_Date   → keep missing; flag the record
  """)

    missing_counts = df.isnull().sum()
    missing_pct    = (df.isnull().mean() * 100).round(2)

    missing_summary = pd.DataFrame({
        "Column"       : missing_counts.index,
        "Missing_Count": missing_counts.values,
        "Missing_%"    : missing_pct.values,
        "Recommendation": [
            "Fill with median (numerical)" if col in ["Age","Teaching_Rating","Campus_Facilities_Rating"]
            else "Fill with mode (categorical)" if col in ["Gender","Department","Satisfaction_Level","Year_of_Study"]
            else "Fill with 'Not Provided'" if col == "Course_Feedback"
            else "Flag; keep missing"
            for col in missing_counts.index
        ]
    }).set_index("Column")

    print(missing_summary[missing_summary["Missing_Count"] > 0].to_string())
    total_missing = missing_counts.sum()
    print(f"\n  Total missing cells : {total_missing}")
    print(f"  Columns with gaps   : {(missing_counts > 0).sum()}")

    validation_results["missing"] = {
        "total"        : int(total_missing),
        "by_column"    : missing_counts[missing_counts > 0].to_dict(),
        "summary_df"   : missing_summary
    }

    # ═══════════════════════════════════════════════════════════════════════
    # CHECK 2: DUPLICATE RECORDS
    # ═══════════════════════════════════════════════════════════════════════
    section("DUPLICATE RECORDS", 2)
    print("""
  WHAT ARE DUPLICATES?
  --------------------
  A duplicate row is an exact copy of another row.
  Example: A student submits the survey twice with identical answers.

  WHY IT MATTERS:
  Duplicates make our statistics wrong. If 5 students appear twice,
  our count of 150 is actually only 145 real responses.

  HOW TO HANDLE:
  - Keep the FIRST occurrence of each duplicate.
  - Remove all other copies.
  - Save the removed rows separately for transparency.
  """)

    full_duplicates  = df.duplicated()
    dup_count        = full_duplicates.sum()
    dup_rows         = df[full_duplicates]

    print(f"  Fully duplicated rows found: {dup_count}")
    if dup_count > 0:
        print("\n  Duplicate rows:")
        print(dup_rows.to_string())

    validation_results["duplicates"] = {
        "count"  : int(dup_count),
        "indices": list(dup_rows.index)
    }

    # ═══════════════════════════════════════════════════════════════════════
    # CHECK 3: CATEGORY CONSISTENCY
    # ═══════════════════════════════════════════════════════════════════════
    section("CATEGORY CONSISTENCY", 3)
    print("""
  WHAT IS CATEGORY INCONSISTENCY?
  --------------------------------
  Category inconsistency means the same thing is written in different ways.
  Example:  "Computer Science", "computer science", "CS", "Comp. Sci"
            — these all mean the same department but Python sees them
              as 4 different categories!

  WHY IT MATTERS:
  If you count how many students are in "Computer Science", you will miss
  students recorded as "CS" or "computer science".

  HOW TO FIX:
  - Strip extra spaces: "Mechanical " → "Mechanical"
  - Title-case: "computer science" → "Computer Science"
  - Map abbreviations to full names: "CS" → "Computer Science"
  """)

    # Department mapping
    dept_mapping = {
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
        "mechanical "       : "Mechanical",   # trailing space
        "civil"             : "Civil",
        "CIVIL"             : "Civil",
    }

    # Satisfaction mapping
    sat_mapping = {
        "very satisfied"      : "Very Satisfied",
        "VERY SATISFIED"      : "Very Satisfied",
        "very satisfied "     : "Very Satisfied",
        "satisfied"           : "Satisfied",
        "SATISFIED"           : "Satisfied",
        "satisfied "          : "Satisfied",
        "neutral"             : "Neutral",
        "NEUTRAL"             : "Neutral",
        "neutral "            : "Neutral",
        "neutal"              : "Neutral",     # typo fix
        "dissatisfied"        : "Dissatisfied",
        "DISSATISFIED"        : "Dissatisfied",
        "very dissatisfied"   : "Very Dissatisfied",
        "VERY DISSATISFIED"   : "Very Dissatisfied",
        "very dissatisfied "  : "Very Dissatisfied",
        "satisfd"             : "Satisfied",   # abbreviation/typo fix
    }

    # Find inconsistent department values
    dept_values = df["Department"].dropna().unique()
    inconsistent_depts = [
        v for v in dept_values if v not in VALID_DEPARTMENTS
    ]
    print(f"\n  Department — invalid/inconsistent values ({len(inconsistent_depts)}):")
    for v in inconsistent_depts:
        count = (df["Department"] == v).sum()
        mapped = dept_mapping.get(str(v).strip(), "⚠ No mapping defined")
        print(f"    '{v}'  ({count} records)  →  maps to: '{mapped}'")

    # Find inconsistent satisfaction values
    sat_values = df["Satisfaction_Level"].dropna().unique()
    inconsistent_sat = [
        v for v in sat_values if v not in VALID_SATISFACTION
    ]
    print(f"\n  Satisfaction_Level — invalid/inconsistent values ({len(inconsistent_sat)}):")
    for v in inconsistent_sat:
        count = (df["Satisfaction_Level"] == v).sum()
        mapped = sat_mapping.get(str(v).strip().lower(), "⚠ No mapping (will be flagged)")
        print(f"    '{v}'  ({count} records)  →  maps to: '{mapped}'")

    validation_results["category"] = {
        "inconsistent_dept_count": len(inconsistent_depts),
        "inconsistent_sat_count" : len(inconsistent_sat),
        "dept_mapping"           : dept_mapping,
        "sat_mapping"            : sat_mapping,
        "inconsistent_depts"     : inconsistent_depts,
        "inconsistent_sat"       : inconsistent_sat,
    }

    # ═══════════════════════════════════════════════════════════════════════
    # CHECK 4: DATA TYPE AND FORMAT VALIDATION
    # ═══════════════════════════════════════════════════════════════════════
    section("DATA TYPE AND FORMAT VALIDATION", 4)
    print("""
  WHAT ARE DATA TYPE PROBLEMS?
  ----------------------------
  Each column should have one consistent type:
    Age           → whole number (integer)
    Ratings       → whole number (integer, 1–5)
    Response_Date → date (YYYY-MM-DD)
    Student_ID    → text starting with "STU" followed by 4 digits

  WHY IT MATTERS:
  If Age has text values, we cannot calculate average age.
  If dates have different formats, we cannot sort by date.
  """)

    type_issues = []

    # Check Age is numeric
    non_numeric_age = df["Age"].apply(
        lambda x: not (pd.isna(x) or str(x).replace('.','',1).lstrip('-').isdigit())
    ).sum()
    print(f"\n  Age — non-numeric values     : {non_numeric_age}")
    if non_numeric_age > 0:
        type_issues.append(f"Age has {non_numeric_age} non-numeric values")

    # Check Ratings are numeric
    for rating_col in ["Teaching_Rating", "Campus_Facilities_Rating"]:
        non_num = df[rating_col].apply(
            lambda x: not (pd.isna(x) or str(x).replace('.','',1).lstrip('-').isdigit())
        ).sum()
        print(f"  {rating_col:<35}: {non_num} non-numeric values")
        if non_num > 0:
            type_issues.append(f"{rating_col} has {non_num} non-numeric values")

    # Check Student_ID format
    invalid_ids = df["Student_ID"].apply(
        lambda x: not bool(re.match(r'^STU\d{4}$', str(x)))
    ).sum()
    print(f"  Student_ID format issues     : {invalid_ids}")

    # Check Response_Date parseability
    def try_parse_date(val):
        if pd.isna(val):
            return False   # already missing, not an invalid format
        for fmt in ["%Y-%m-%d", "%d-%m-%Y", "%m/%d/%Y", "%Y.%m.%d", "%d-%b-%Y"]:
            try:
                datetime.strptime(str(val), fmt)
                return True
            except ValueError:
                continue
        return False   # unparseable

    date_parseable = df["Response_Date"].apply(try_parse_date)
    date_non_std   = df["Response_Date"].apply(
        lambda x: (not pd.isna(x))
                  and try_parse_date(x)
                  and not bool(re.match(r'^\d{4}-\d{2}-\d{2}$', str(x)))
    ).sum()
    date_unparseable = (~date_parseable & df["Response_Date"].notna()).sum()
    print(f"  Response_Date non-std format : {date_non_std}")
    print(f"  Response_Date unparseable    : {date_unparseable}")

    validation_results["dtypes"] = {
        "non_numeric_age"         : int(non_numeric_age),
        "invalid_student_ids"     : int(invalid_ids),
        "date_non_standard"       : int(date_non_std),
        "date_unparseable"        : int(date_unparseable),
        "type_issues"             : type_issues
    }

    # ═══════════════════════════════════════════════════════════════════════
    # CHECK 5: VALID VALUE AND RANGE CHECK
    # ═══════════════════════════════════════════════════════════════════════
    section("VALID VALUE AND RANGE CHECK", 5)
    print("""
  WHAT IS A RANGE CHECK?
  ----------------------
  Even if a value is numeric, it might be out of the allowed range.
  Example: A rating of 7 is a number, but ratings must be 1–5.
           A student age of 5 is a number, but no 5-year-old is in college.

  RULES:
    Age                      : 15 to 35
    Teaching_Rating          : 1 to 5
    Campus_Facilities_Rating : 1 to 5
    Year_of_Study            : 1, 2, 3, or 4
    Satisfaction_Level       : must be one of 5 valid categories
  """)

    range_issues = {}

    # Age range
    age_numeric = pd.to_numeric(df["Age"], errors="coerce")
    invalid_age = ((age_numeric < VALID_AGE_MIN) | (age_numeric > VALID_AGE_MAX)).sum()
    print(f"  Age out of range (< {VALID_AGE_MIN} or > {VALID_AGE_MAX})  : {invalid_age} records")
    range_issues["invalid_age"] = int(invalid_age)

    # Rating ranges
    for col in ["Teaching_Rating", "Campus_Facilities_Rating"]:
        col_num = pd.to_numeric(df[col], errors="coerce")
        invalid = ((col_num < VALID_RATING_MIN) | (col_num > VALID_RATING_MAX)).sum()
        print(f"  {col:<35}: {invalid} invalid ratings")
        range_issues[f"invalid_{col}"] = int(invalid)

    # Year of Study
    year_num     = pd.to_numeric(df["Year_of_Study"], errors="coerce")
    invalid_year = (~year_num.isin(VALID_YEARS) & year_num.notna()).sum()
    print(f"  Year_of_Study invalid          : {invalid_year} records")
    range_issues["invalid_year"] = int(invalid_year)

    # Satisfaction valid values
    invalid_sat = (~df["Satisfaction_Level"].isin(VALID_SATISFACTION) &
                   df["Satisfaction_Level"].notna()).sum()
    print(f"  Satisfaction_Level invalid     : {invalid_sat} records")
    range_issues["invalid_satisfaction"] = int(invalid_sat)

    # Show invalid records
    total_invalid_ratings = (
        range_issues["invalid_Teaching_Rating"] +
        range_issues["invalid_Campus_Facilities_Rating"]
    )
    print(f"\n  Total invalid rating cells     : {total_invalid_ratings}")

    # Flag rows with any invalid rating
    tr_num  = pd.to_numeric(df["Teaching_Rating"], errors="coerce")
    cfr_num = pd.to_numeric(df["Campus_Facilities_Rating"], errors="coerce")
    invalid_rating_mask = (
        ((tr_num  < VALID_RATING_MIN) | (tr_num  > VALID_RATING_MAX)) |
        ((cfr_num < VALID_RATING_MIN) | (cfr_num > VALID_RATING_MAX))
    )
    if invalid_rating_mask.sum() > 0:
        print("\n  Rows with invalid ratings:")
        cols_show = ["Student_ID", "Teaching_Rating", "Campus_Facilities_Rating"]
        print(df.loc[invalid_rating_mask, cols_show].to_string())

    validation_results["ranges"] = range_issues

    # ── PRINT VALIDATION SUMMARY ─────────────────────────────────────────────
    section("VALIDATION SUMMARY")
    print(f"""
  CHECK 1 — Missing values           : {validation_results['missing']['total']} cells
  CHECK 2 — Duplicate records        : {validation_results['duplicates']['count']} rows
  CHECK 3 — Inconsistent dept labels : {validation_results['category']['inconsistent_dept_count']} values
           — Inconsistent sat labels : {validation_results['category']['inconsistent_sat_count']} values
  CHECK 4 — Type / format issues     : dates={validation_results['dtypes']['date_non_standard']+validation_results['dtypes']['date_unparseable']}
  CHECK 5 — Invalid ratings          : {total_invalid_ratings} cells
           — Invalid age values      : {range_issues['invalid_age']} records
  """)

    return validation_results


# ─────────────────────────────────────────────────────────────────────────────
# RUN
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    results = run_validation()
    print("✓ Validation complete.")
