"""
data_generation.py
==================
PROJECT: Student Survey Data Quality Review
PURPOSE: Generate 150 synthetic student survey records with intentional
         data quality issues for learning purposes.

WHAT THIS FILE DOES (Beginner Explanation):
-------------------------------------------
Think of this file as a "data factory."
It creates fake (synthetic) student survey records that look like real data.
We intentionally add mistakes to the data so we can practice finding
and fixing them — just like a real data analyst does.

SYNTHETIC DATA DISCLAIMER:
---------------------------
All 150 records in this dataset are entirely SYNTHETIC (computer-generated).
No real student information is used. This dataset is created purely for
learning data analytics concepts.
"""

# ─────────────────────────────────────────────────────────────────────────────
# STEP 1: Import the tools we need
# ─────────────────────────────────────────────────────────────────────────────
# pandas  → helps us work with tables of data (like Excel in Python)
# numpy   → helps us do math and work with numbers
# random  → helps us pick random values
# os      → helps us work with folders and files

import pandas as pd
import numpy as np
import random
import os
from datetime import datetime, timedelta

# ─────────────────────────────────────────────────────────────────────────────
# STEP 2: Set a random seed so we always get the same "random" data
# ─────────────────────────────────────────────────────────────────────────────
# Why? Because we want the dataset to be consistent every time you run this.
# Without a seed, you'd get different data each time.
random.seed(42)
np.random.seed(42)

# ─────────────────────────────────────────────────────────────────────────────
# STEP 3: Define allowed values for each column
# ─────────────────────────────────────────────────────────────────────────────

TOTAL_RECORDS = 150          # We want exactly 150 student responses

# Correct department names
DEPARTMENTS = [
    "Computer Science",
    "Information Science",
    "Electronics",
    "Mechanical",
    "Civil"
]

# Correct satisfaction labels
SATISFACTION_LEVELS = [
    "Very Satisfied",
    "Satisfied",
    "Neutral",
    "Dissatisfied",
    "Very Dissatisfied"
]

# Valid rating range: 1 to 5
VALID_RATINGS = [1, 2, 3, 4, 5]

# Course feedback options (text responses)
COURSE_FEEDBACK_OPTIONS = [
    "Excellent course content",
    "Good teaching methods",
    "Need more practical sessions",
    "Very helpful faculty",
    "More resources needed",
    "Satisfactory overall",
    "Needs improvement",
    "Great learning experience",
    "Average course structure",
    "Very well organized"
]

# Year of study options
YEARS_OF_STUDY = [1, 2, 3, 4]

# ─────────────────────────────────────────────────────────────────────────────
# STEP 4: Helper function to create a random date
# ─────────────────────────────────────────────────────────────────────────────
def random_date(start_year=2024, end_year=2025):
    """
    Creates a random date between Jan 2024 and Dec 2025.
    Returns the date as a string in YYYY-MM-DD format.
    """
    start = datetime(start_year, 1, 1)
    end   = datetime(end_year, 12, 31)
    delta = end - start
    random_days = random.randint(0, delta.days)
    return (start + timedelta(days=random_days)).strftime("%Y-%m-%d")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 5: Generate CLEAN base records (120 clean rows)
# ─────────────────────────────────────────────────────────────────────────────
# We start with 120 clean records, then add 30 with intentional problems.

def generate_clean_records(n):
    """
    Generate n perfectly clean student survey records.
    Every value is correct and complete.
    """
    records = []
    for i in range(1, n + 1):
        record = {
            "Student_ID"              : f"STU{i:04d}",
            "Age"                     : random.randint(18, 25),
            "Gender"                  : random.choice(["Male", "Female", "Other"]),
            "Department"              : random.choice(DEPARTMENTS),
            "Year_of_Study"           : random.choice(YEARS_OF_STUDY),
            "Satisfaction_Level"      : random.choice(SATISFACTION_LEVELS),
            "Course_Feedback"         : random.choice(COURSE_FEEDBACK_OPTIONS),
            "Teaching_Rating"         : random.choice(VALID_RATINGS),
            "Campus_Facilities_Rating": random.choice(VALID_RATINGS),
            "Response_Date"           : random_date()
        }
        records.append(record)
    return records

# ─────────────────────────────────────────────────────────────────────────────
# STEP 6: Introduce intentional data quality issues
# ─────────────────────────────────────────────────────────────────────────────
# This section deliberately adds errors to the data.
# In real life, data has errors because:
#   - People type things differently ("computer science" vs "Computer Science")
#   - Forms have bugs
#   - Some people skip questions (missing values)
#   - Data comes from multiple sources with different formats

# ───── ISSUE LOG ─────────────────────────────────────────────────────────────
# We track every intentional issue so we can verify our cleaning later.
ISSUE_LOG = {
    "missing_values"          : [],   # List of (row_index, column) pairs
    "duplicates"              : [],   # List of row indices that are duplicates
    "inconsistent_department" : [],   # List of (row_index, bad_value) pairs
    "inconsistent_satisfaction": [],  # List of (row_index, bad_value) pairs
    "invalid_ratings"         : [],   # List of (row_index, column, bad_value)
    "invalid_dates"           : [],   # List of (row_index, bad_value)
}

def introduce_issues(records):
    """
    Takes the list of clean records and introduces realistic data quality issues.
    Returns a modified list of records (with issues added).
    """

    # ── ISSUE TYPE 1: Missing Values (inject into ~15 rows) ──────────────────
    # We will randomly blank out some cells in the dataset.
    # In survey data, people often skip questions they don't want to answer.
    missing_targets = [
        (10,  "Age"),
        (22,  "Gender"),
        (35,  "Department"),
        (48,  "Satisfaction_Level"),
        (61,  "Teaching_Rating"),
        (74,  "Campus_Facilities_Rating"),
        (87,  "Course_Feedback"),
        (100, "Year_of_Study"),
        (112, "Gender"),
        (120, "Age"),
        (5,   "Teaching_Rating"),
        (18,  "Satisfaction_Level"),
        (30,  "Campus_Facilities_Rating"),
        (45,  "Course_Feedback"),
        (58,  "Response_Date"),
    ]
    for (idx, col) in missing_targets:
        if idx < len(records):
            records[idx][col] = np.nan
            ISSUE_LOG["missing_values"].append((idx, col))

    # ── ISSUE TYPE 2: Duplicate Records (inject 5 duplicates) ────────────────
    # Sometimes the same person submits the form twice, or data is copied twice.
    # We duplicate rows 20, 40, 60, 80, 100 and append them at the end.
    duplicate_source_indices = [20, 40, 60, 80, 100]
    for src_idx in duplicate_source_indices:
        dup_record = records[src_idx].copy()
        records.append(dup_record)
        ISSUE_LOG["duplicates"].append(src_idx)

    # ── ISSUE TYPE 3: Inconsistent Department Labels (10 rows) ───────────────
    # People type department names in different ways.
    # Example: "computer science", "CS", "Comp. Sci"
    dept_inconsistencies = {
        2 : "computer science",        # all lowercase
        15: "COMPUTER SCIENCE",        # all uppercase
        28: "CS",                      # abbreviation
        41: "information science",     # lowercase
        54: "ISE",                     # abbreviation
        67: "Information science",     # mixed case
        80: "electronics",             # lowercase
        93: "ECE",                     # abbreviation
        106:"mechanical ",             # trailing space
        119:"CIVIL",                   # uppercase
    }
    for (idx, bad_val) in dept_inconsistencies.items():
        if idx < len(records):
            records[idx]["Department"] = bad_val
            ISSUE_LOG["inconsistent_department"].append((idx, bad_val))

    # ── ISSUE TYPE 4: Inconsistent Satisfaction Labels (8 rows) ──────────────
    # People type satisfaction labels in different ways.
    sat_inconsistencies = {
        7 : "very satisfied",          # lowercase
        19: "SATISFIED",               # uppercase
        31: "satisfied ",              # trailing space
        43: "Neutral ",                # trailing space
        55: "dissatisfied",            # lowercase
        68: "Very Dissatisfied ",      # trailing space
        81: "Neutal",                  # typo
        94: "Satisfd",                 # abbreviation/typo
    }
    for (idx, bad_val) in sat_inconsistencies.items():
        if idx < len(records):
            records[idx]["Satisfaction_Level"] = bad_val
            ISSUE_LOG["inconsistent_satisfaction"].append((idx, bad_val))

    # ── ISSUE TYPE 5: Invalid Rating Values (8 rows) ─────────────────────────
    # Ratings should be 1-5. Sometimes people enter 0, 6, or negative numbers.
    rating_issues = [
        (3,   "Teaching_Rating",          0),    # below minimum
        (16,  "Teaching_Rating",          6),    # above maximum
        (29,  "Campus_Facilities_Rating", 0),    # below minimum
        (42,  "Campus_Facilities_Rating", 7),    # way above maximum
        (56,  "Teaching_Rating",         -1),    # negative
        (70,  "Campus_Facilities_Rating", 10),   # out of range
        (83,  "Teaching_Rating",          99),   # clearly wrong
        (97,  "Campus_Facilities_Rating", -2),   # negative
    ]
    for (idx, col, bad_val) in rating_issues:
        if idx < len(records):
            records[idx][col] = bad_val
            ISSUE_LOG["invalid_ratings"].append((idx, col, bad_val))

    # ── ISSUE TYPE 6: Invalid Date Formats (5 rows) ───────────────────────────
    # Dates can be entered in many formats. We introduce non-standard formats.
    date_issues = {
        9  : "28-11-2024",     # DD-MM-YYYY format
        23 : "11/15/2024",     # MM/DD/YYYY format
        37 : "2024.07.20",     # dots instead of dashes
        51 : "20-Aug-2024",    # text month
        65 : "InvalidDate",    # completely wrong
    }
    for (idx, bad_val) in date_issues.items():
        if idx < len(records):
            records[idx]["Response_Date"] = bad_val
            ISSUE_LOG["invalid_dates"].append((idx, bad_val))

    return records


# ─────────────────────────────────────────────────────────────────────────────
# STEP 7: Main function — put it all together
# ─────────────────────────────────────────────────────────────────────────────
def main():
    print("=" * 65)
    print("  STUDENT SURVEY DATA GENERATION")
    print("  Synthetic Practice Dataset — NOT Real Student Data")
    print("=" * 65)

    # Generate 120 clean records
    print("\n[1/4] Generating 120 clean base records...")
    records = generate_clean_records(120)
    print(f"      ✓ {len(records)} clean records created.")

    # Introduce issues (this also adds 5 duplicate rows, making total = 125+)
    print("\n[2/4] Introducing controlled data quality issues...")
    records = introduce_issues(records)
    # After duplicates are appended, we have 120 + 5 = 125 rows.
    # But we want exactly 150. Let's add 25 more clean records to reach 150.
    # We continue Student_ID numbering from 121 onwards.
    extra_records = generate_clean_records(25)
    # Renumber Student_IDs for extra records so they don't clash
    for i, rec in enumerate(extra_records):
        rec["Student_ID"] = f"STU{130 + i:04d}"
    records.extend(extra_records)
    print(f"      ✓ Issues introduced. Total records (with duplicates): {len(records)}")

    # Trim to exactly 150 rows
    records = records[:150]
    print(f"      ✓ Trimmed to exactly {len(records)} rows.")

    # Build the DataFrame
    print("\n[3/4] Building the DataFrame...")
    df = pd.DataFrame(records)

    # Reset index starting from 0
    df.reset_index(drop=True, inplace=True)

    # Save to CSV
    print("\n[4/4] Saving raw dataset...")
    output_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "data",
        "raw_student_survey.csv"
    )
    df.to_csv(output_path, index=False)
    print(f"      ✓ Saved to: {output_path}")

    # ── Print Issue Summary ──────────────────────────────────────────────────
    print("\n" + "─" * 65)
    print("  INTENTIONAL ISSUE SUMMARY (For Verification)")
    print("─" * 65)
    print(f"  Missing values introduced    : {len(ISSUE_LOG['missing_values'])} cells")
    print(f"  Duplicate records added      : {len(ISSUE_LOG['duplicates'])} rows")
    print(f"  Inconsistent dept labels     : {len(ISSUE_LOG['inconsistent_department'])} rows")
    print(f"  Inconsistent satisfaction    : {len(ISSUE_LOG['inconsistent_satisfaction'])} rows")
    print(f"  Invalid rating values        : {len(ISSUE_LOG['invalid_ratings'])} cells")
    print(f"  Invalid date formats         : {len(ISSUE_LOG['invalid_dates'])} rows")
    total_issues = (
        len(ISSUE_LOG['missing_values'])
        + len(ISSUE_LOG['duplicates'])
        + len(ISSUE_LOG['inconsistent_department'])
        + len(ISSUE_LOG['inconsistent_satisfaction'])
        + len(ISSUE_LOG['invalid_ratings'])
        + len(ISSUE_LOG['invalid_dates'])
    )
    print(f"  TOTAL issues introduced      : {total_issues}")
    print("─" * 65)
    print(f"\n  Dataset shape : {df.shape[0]} rows × {df.shape[1]} columns")
    print("  Generation complete!\n")

    return df, ISSUE_LOG


# ─────────────────────────────────────────────────────────────────────────────
# STEP 8: Run the script
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    df, issues = main()
    print("\nFirst 5 rows of the generated dataset:")
    print(df.head().to_string())
