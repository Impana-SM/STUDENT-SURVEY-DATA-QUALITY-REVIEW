"""
generate_excel.py
=================
PROJECT: Student Survey Data Quality Review
PURPOSE: Create the Excel workbook with all required sheets.

WHAT THIS FILE DOES:
--------------------
This script creates an Excel workbook with 6 sheets covering
raw data, cleaned data, and analysis summaries.
It also auto-formats the sheets for readability.
"""

import pandas as pd
import numpy as np
import os
from openpyxl import Workbook
from openpyxl.styles import (
    PatternFill, Font, Alignment, Border, Side
)
from openpyxl.utils import get_column_letter
from openpyxl.utils.dataframe import dataframe_to_rows

# ─────────────────────────────────────────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────────────────────────────────────────
BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR    = os.path.join(BASE_DIR, "data")
EXCEL_DIR   = os.path.join(BASE_DIR, "excel")
RAW_CSV     = os.path.join(DATA_DIR, "raw_student_survey.csv")
CLEANED_CSV = os.path.join(DATA_DIR, "cleaned_student_survey.csv")
FLAGGED_CSV = os.path.join(DATA_DIR, "rejected_or_flagged_records.csv")
DQ_CSV      = os.path.join(BASE_DIR, "reports", "data_quality_report.csv")
EXCEL_PATH  = os.path.join(EXCEL_DIR, "student_survey_analysis.xlsx")

# ─────────────────────────────────────────────────────────────────────────────
# STYLING HELPERS
# ─────────────────────────────────────────────────────────────────────────────
HEADER_FILL   = PatternFill("solid", fgColor="1F4E79")   # dark blue
HEADER_FONT   = Font(color="FFFFFF", bold=True, size=11)
ALT_FILL      = PatternFill("solid", fgColor="DEEAF1")   # light blue
WARN_FILL     = PatternFill("solid", fgColor="FFE699")   # yellow
ERROR_FILL    = PatternFill("solid", fgColor="FF7675")   # red
GREEN_FILL    = PatternFill("solid", fgColor="C6EFCE")   # green
TITLE_FONT    = Font(bold=True, size=14, color="1F4E79")
SUBTITLE_FONT = Font(bold=True, size=11, color="2F5496")
NORMAL_ALIGN  = Alignment(wrap_text=True, vertical="top")
CENTER_ALIGN  = Alignment(horizontal="center", vertical="center", wrap_text=True)

thin = Side(style="thin", color="B0B0B0")
THIN_BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)


def style_header_row(ws, row_num, num_cols):
    for col in range(1, num_cols + 1):
        cell = ws.cell(row=row_num, column=col)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = CENTER_ALIGN
        cell.border = THIN_BORDER


def auto_col_width(ws, min_width=10, max_width=40):
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            try:
                if cell.value:
                    max_len = max(max_len, len(str(cell.value)))
            except Exception:
                pass
        ws.column_dimensions[col_letter].width = min(max(max_len + 2, min_width), max_width)


def write_df_to_sheet(ws, df, start_row=1):
    """Write a DataFrame to a worksheet starting at start_row."""
    # Header
    for col_idx, col_name in enumerate(df.columns, 1):
        ws.cell(row=start_row, column=col_idx, value=col_name)
    style_header_row(ws, start_row, len(df.columns))
    # Data
    for row_idx, row_data in enumerate(df.itertuples(index=False), start_row + 1):
        for col_idx, val in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=val)
            cell.alignment = NORMAL_ALIGN
            cell.border = THIN_BORDER
            if row_idx % 2 == 0:
                cell.fill = ALT_FILL


def add_title(ws, title, subtitle="", row=1):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=10)
    cell = ws.cell(row=row, column=1, value=title)
    cell.font = TITLE_FONT
    cell.alignment = CENTER_ALIGN
    if subtitle:
        ws.merge_cells(start_row=row+1, start_column=1, end_row=row+1, end_column=10)
        cell2 = ws.cell(row=row+1, column=1, value=subtitle)
        cell2.font = SUBTITLE_FONT
        cell2.alignment = CENTER_ALIGN


# ─────────────────────────────────────────────────────────────────────────────
# BUILD WORKBOOK
# ─────────────────────────────────────────────────────────────────────────────
def build_excel():
    print("\n" + "=" * 65)
    print("  GENERATING EXCEL WORKBOOK")
    print("=" * 65)

    df_raw     = pd.read_csv(RAW_CSV)
    df_cleaned = pd.read_csv(CLEANED_CSV)
    df_flagged = pd.read_csv(FLAGGED_CSV)
    df_dq      = pd.read_csv(DQ_CSV)

    wb = Workbook()
    wb.remove(wb.active)   # remove default empty sheet

    # ════════════════════════════════════════════════════════════════════════
    # SHEET 1: Raw_Data
    # ════════════════════════════════════════════════════════════════════════
    print("\n  [1/6] Creating Raw_Data sheet...")
    ws1 = wb.create_sheet("Raw_Data")
    add_title(ws1,
              "STUDENT SURVEY RAW DATA",
              "SYNTHETIC PRACTICE DATA — NOT REAL STUDENT INFORMATION", row=1)
    ws1.append([])  # blank row
    write_df_to_sheet(ws1, df_raw, start_row=4)
    auto_col_width(ws1)
    ws1.freeze_panes = "A5"
    print(f"      ✓ {len(df_raw)} rows written.")

    # ════════════════════════════════════════════════════════════════════════
    # SHEET 2: Cleaned_Data
    # ════════════════════════════════════════════════════════════════════════
    print("\n  [2/6] Creating Cleaned_Data sheet...")
    ws2 = wb.create_sheet("Cleaned_Data")
    add_title(ws2,
              "STUDENT SURVEY CLEANED DATA",
              f"Records cleaned and validated | Total: {len(df_cleaned)}", row=1)
    ws2.append([])
    write_df_to_sheet(ws2, df_cleaned, start_row=4)
    auto_col_width(ws2)
    ws2.freeze_panes = "A5"
    print(f"      ✓ {len(df_cleaned)} rows written.")

    # ════════════════════════════════════════════════════════════════════════
    # SHEET 3: Missing_Value_Analysis
    # ════════════════════════════════════════════════════════════════════════
    print("\n  [3/6] Creating Missing_Value_Analysis sheet...")
    ws3 = wb.create_sheet("Missing_Value_Analysis")
    add_title(ws3, "MISSING VALUE ANALYSIS", row=1)
    ws3.append([])

    missing_data = {
        "Column"            : list(df_raw.columns),
        "Total Rows"        : [len(df_raw)] * len(df_raw.columns),
        "Missing Count"     : [df_raw[c].isna().sum() for c in df_raw.columns],
        "Missing %"         : [(df_raw[c].isna().mean() * 100).round(2) for c in df_raw.columns],
        "Excel COUNTBLANK"  : [f'=COUNTBLANK(Raw_Data!{get_column_letter(i+1)}5:{get_column_letter(i+1)}154)'
                               for i in range(len(df_raw.columns))],
        "Handling Strategy" : [
            "Fill with median" if c in ["Age","Teaching_Rating","Campus_Facilities_Rating"]
            else "Fill with mode" if c in ["Gender","Department","Satisfaction_Level","Year_of_Study"]
            else "Fill with 'Not Provided'" if c == "Course_Feedback"
            else "Leave missing (cannot invent dates)"
            for c in df_raw.columns
        ]
    }
    missing_df = pd.DataFrame(missing_data)
    write_df_to_sheet(ws3, missing_df, start_row=4)

    # Colour-code rows with missing values
    for row_idx in range(5, 5 + len(missing_df)):
        miss_count = ws3.cell(row=row_idx, column=3).value
        if isinstance(miss_count, int) and miss_count > 0:
            for col_idx in range(1, len(missing_df.columns) + 1):
                ws3.cell(row=row_idx, column=col_idx).fill = WARN_FILL

    # Add Excel formulas explanation
    start_note = 5 + len(missing_df) + 2
    notes = [
        ["EXCEL FORMULAS FOR MISSING VALUE ANALYSIS", "", ""],
        ["Formula", "Example", "What it does"],
        ["=COUNTBLANK(range)", "=COUNTBLANK(B5:B154)", "Counts empty/blank cells in a range"],
        ["=COUNTA(range)", "=COUNTA(B5:B154)", "Counts non-empty cells"],
        ["=COUNTBLANK(range)/COUNT(range)*100", "=COUNTBLANK(B5:B154)/150*100", "Missing percentage"],
        ["=IF(COUNTBLANK(B5)>0,\"Missing\",\"OK\")", "", "Flag individual missing cell"],
    ]
    for i, note_row in enumerate(notes):
        for j, val in enumerate(note_row):
            cell = ws3.cell(row=start_note + i, column=j + 1, value=val)
            if i == 0:
                cell.font = TITLE_FONT
            elif i == 1:
                cell.font = Font(bold=True)

    auto_col_width(ws3)
    print("      ✓ Done.")

    # ════════════════════════════════════════════════════════════════════════
    # SHEET 4: Duplicate_Analysis
    # ════════════════════════════════════════════════════════════════════════
    print("\n  [4/6] Creating Duplicate_Analysis sheet...")
    ws4 = wb.create_sheet("Duplicate_Analysis")
    add_title(ws4, "DUPLICATE RECORD ANALYSIS", row=1)
    ws4.append([])

    dup_summary = pd.DataFrame({
        "Metric"         : ["Total Raw Records", "Duplicate Rows Found", "Rows After Deduplication", "Reduction %"],
        "Value"          : [
            len(df_raw),
            df_raw.duplicated().sum(),
            len(df_raw) - df_raw.duplicated().sum(),
            round(df_raw.duplicated().sum() / len(df_raw) * 100, 2)
        ],
        "Notes"          : [
            "Including all rows",
            "Exact full-row duplicates",
            "After keeping first occurrence",
            "Percentage of data that was duplicate"
        ]
    })
    write_df_to_sheet(ws4, dup_summary, start_row=4)

    # Show actual duplicate rows
    dup_rows = df_raw[df_raw.duplicated(keep=False)]
    if len(dup_rows) > 0:
        ws4.append([])
        ws4.cell(row=4 + len(dup_summary) + 3, column=1, value="DUPLICATE ROWS DETAIL").font = SUBTITLE_FONT
        write_df_to_sheet(ws4, dup_rows.reset_index(drop=True), start_row=4 + len(dup_summary) + 4)
        # Highlight them red
        for row_idx in range(4 + len(dup_summary) + 5, 4 + len(dup_summary) + 5 + len(dup_rows)):
            for col_idx in range(1, len(dup_rows.columns) + 1):
                ws4.cell(row=row_idx, column=col_idx).fill = ERROR_FILL

    # Excel formulas
    note_start = 4 + len(dup_summary) + 5 + len(dup_rows) + 3
    excel_notes = [
        ["EXCEL FORMULA TO FIND DUPLICATES", "", ""],
        ["Formula", "Description", ""],
        ["=COUNTIF($A$5:$A$154,A5)>1", "Returns TRUE if Student_ID appears more than once", ""],
        ["Use Conditional Formatting → Highlight Duplicate Values", "", ""],
        ["Data → Remove Duplicates → Select all columns", "", ""],
    ]
    for i, nr in enumerate(excel_notes):
        for j, v in enumerate(nr):
            cell = ws4.cell(row=note_start + i, column=j + 1, value=v)
            if i == 0:
                cell.font = TITLE_FONT
            elif i == 1:
                cell.font = Font(bold=True)

    auto_col_width(ws4)
    print("      ✓ Done.")

    # ════════════════════════════════════════════════════════════════════════
    # SHEET 5: Category_Validation
    # ════════════════════════════════════════════════════════════════════════
    print("\n  [5/6] Creating Category_Validation sheet...")
    ws5 = wb.create_sheet("Category_Validation")
    add_title(ws5, "CATEGORY VALIDATION", row=1)
    ws5.append([])

    # Department value counts
    dept_counts = df_raw["Department"].value_counts(dropna=False).reset_index()
    dept_counts.columns = ["Department Value (Raw)", "Count"]
    dept_counts["Is Valid?"] = dept_counts["Department Value (Raw)"].apply(
        lambda x: "✓ Valid" if x in ["Computer Science","Information Science","Electronics","Mechanical","Civil"]
        else "✗ Invalid / Inconsistent"
    )

    sat_counts = df_raw["Satisfaction_Level"].value_counts(dropna=False).reset_index()
    sat_counts.columns = ["Satisfaction Value (Raw)", "Count"]
    sat_counts["Is Valid?"] = sat_counts["Satisfaction Value (Raw)"].apply(
        lambda x: "✓ Valid" if x in ["Very Satisfied","Satisfied","Neutral","Dissatisfied","Very Dissatisfied"]
        else "✗ Invalid / Inconsistent"
    )

    ws5.cell(row=4, column=1, value="DEPARTMENT VALUES").font = SUBTITLE_FONT
    write_df_to_sheet(ws5, dept_counts, start_row=5)

    for row_idx in range(6, 6 + len(dept_counts)):
        is_valid = ws5.cell(row=row_idx, column=3).value
        fill = GREEN_FILL if "Valid" in str(is_valid) and "✓" in str(is_valid) else WARN_FILL
        for col_idx in range(1, 4):
            ws5.cell(row=row_idx, column=col_idx).fill = fill

    sat_start = 5 + len(dept_counts) + 3
    ws5.cell(row=sat_start - 1, column=1, value="SATISFACTION LEVEL VALUES").font = SUBTITLE_FONT
    write_df_to_sheet(ws5, sat_counts, start_row=sat_start)

    for row_idx in range(sat_start + 1, sat_start + 1 + len(sat_counts)):
        is_valid = ws5.cell(row=row_idx, column=3).value
        fill = GREEN_FILL if "Valid" in str(is_valid) and "✓" in str(is_valid) else WARN_FILL
        for col_idx in range(1, 4):
            ws5.cell(row=row_idx, column=col_idx).fill = fill

    # Excel formulas for category check
    formula_start = sat_start + len(sat_counts) + 3
    excel_cat_notes = [
        ["EXCEL FORMULAS FOR CATEGORY VALIDATION"],
        ["=COUNTIF(D5:D154,\"Computer Science\")", "Count records with exact dept name"],
        ["=TRIM(D5)", "Remove extra spaces from a cell"],
        ["=PROPER(D5)", "Convert to Title Case  (e.g. 'computer science' → 'Computer Science')"],
        ["=UPPER(D5)", "Convert to ALL CAPS"],
        ["=LOWER(D5)", "Convert to all lowercase"],
        ["=IF(TRIM(D5)=\"Computer Science\",\"Valid\",\"Check\")", "Validate single cell"],
        ["Data → Text to Columns: Use to split or clean text columns"],
    ]
    for i, nr in enumerate(excel_cat_notes):
        for j, v in enumerate(nr):
            cell = ws5.cell(row=formula_start + i, column=j + 1, value=v)
            if i == 0:
                cell.font = TITLE_FONT

    auto_col_width(ws5)
    print("      ✓ Done.")

    # ════════════════════════════════════════════════════════════════════════
    # SHEET 6: Data_Quality_Summary
    # ════════════════════════════════════════════════════════════════════════
    print("\n  [6/6] Creating Data_Quality_Summary sheet...")
    ws6 = wb.create_sheet("Data_Quality_Summary")
    add_title(ws6, "DATA QUALITY SUMMARY REPORT", row=1)
    ws6.append([])

    write_df_to_sheet(ws6, df_dq, start_row=4)

    # Highlight important rows
    for row_idx in range(5, 5 + len(df_dq)):
        metric = ws6.cell(row=row_idx, column=1).value
        if metric in ["Final Cleaned Record Count", "Total Flagged/Rejected Records"]:
            for col_idx in range(1, 4):
                ws6.cell(row=row_idx, column=col_idx).fill = GREEN_FILL

    # Key formulas section
    formula_note_start = 5 + len(df_dq) + 3
    summary_formulas = [
        ["KEY EXCEL FORMULAS — SUMMARY SHEET"],
        ["=COUNTA(A:A)-1", "Count non-blank rows (subtract 1 for header)"],
        ["=COUNTBLANK(B5:B154)", "Count blank cells in a column"],
        ["=COUNTIF(D5:D154,\"Computer Science\")", "Count by category"],
        ["=AVERAGE(H5:H154)", "Average of a numeric column"],
        ["=MEDIAN(H5:H154)", "Median of a numeric column"],
        ["=MIN(H5:H154)", "Minimum value in a column"],
        ["=MAX(H5:H154)", "Maximum value in a column"],
        ["=SUMIF(D5:D154,\"Computer Science\",H5:H154)", "Sum ratings for a specific dept"],
        ["=AVERAGEIF(D5:D154,\"Mechanical\",H5:H154)", "Average rating for a specific dept"],
        ["HOW TO CREATE A PIVOT TABLE:"],
        ["1. Select all data in the Cleaned_Data sheet (Ctrl+A)"],
        ["2. Go to Insert → PivotTable → New Worksheet"],
        ["3. Drag 'Department' to Rows, 'Teaching_Rating' to Values"],
        ["4. Set value as 'Average' to see avg rating per department"],
    ]
    for i, nr in enumerate(summary_formulas):
        for j, v in enumerate(nr):
            cell = ws6.cell(row=formula_note_start + i, column=j + 1, value=v)
            if i == 0 or v.startswith("HOW TO"):
                cell.font = TITLE_FONT

    auto_col_width(ws6)
    print("      ✓ Done.")

    # ── SAVE ─────────────────────────────────────────────────────────────────
    wb.save(EXCEL_PATH)
    print(f"\n  ✓ Excel workbook saved: {EXCEL_PATH}")
    return EXCEL_PATH


if __name__ == "__main__":
    path = build_excel()
    print(f"\n✓ Excel generation complete: {path}")
