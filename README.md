# Student Survey Data Quality Review
## A Beginner Data Analytics Project

> **SYNTHETIC DATA**: All 150 records are computer-generated for practice only. No real student data is used.

---

## Project Summary

This project demonstrates a complete Data Quality Review lifecycle using:
- **Python** (Pandas, NumPy, Matplotlib, openpyxl)
- **Microsoft Excel** (6-sheet formatted workbook)
- **150 synthetic student survey records** with controlled quality issues

**What you learn:**
- Data collection structure
- Five-check data validation process
- Data cleaning with justified methods
- Data quality reporting
- Visualisation of data quality issues
- Excel analysis techniques

---

## Actual Data Quality Results

| Issue | Found | Resolved |
|-------|-------|---------|
| Missing values | 15 cells | 13 filled, 2 left (dates) |
| Duplicate rows | 4 | 4 removed |
| Inconsistent dept labels | 10 | 10 standardised |
| Inconsistent satisfaction labels | 8 | 8 standardised |
| Non-standard date formats | 4 | 4 converted |
| Unparseable dates | 1 | 1 flagged |
| Invalid rating values | 8 cells | 8 flagged |
| **Final cleaned records** | **138** | 92% of original |
| **Flagged records** | **8** | Saved separately |

---

## Folder Structure

```
student-survey-data-quality-review/
│
├── data/
│   ├── raw_student_survey.csv           ← 150 rows with intentional errors
│   ├── cleaned_student_survey.csv       ← 138 clean rows
│   └── rejected_or_flagged_records.csv  ← 8 rows with unfixable issues
│
├── python/
│   ├── data_generation.py    ← Creates the synthetic dataset
│   ├── data_understanding.py ← Explores the raw data
│   ├── data_validation.py    ← Five-check validation
│   ├── data_cleaning.py      ← Cleans the data
│   ├── generate_excel.py     ← Creates the Excel workbook
│   └── generate_visualizations.py ← Creates 6 charts
│
├── excel/
│   ├── student_survey_analysis.xlsx  ← 6-sheet Excel workbook
│   └── excel_instructions.md         ← Excel formulas and guidance
│
├── reports/
│   ├── data_quality_report.csv     ← Machine-readable quality metrics
│   ├── data_quality_summary.md     ← Human-readable before/after report
│   ├── data_overview_report.txt    ← Raw data exploration report
│   └── final_findings.md           ← Complete project findings
│
├── visualizations/
│   ├── chart1_missing_values.png
│   ├── chart2_duplicate_analysis.png
│   ├── chart3_satisfaction_distribution.png
│   ├── chart4_department_distribution.png
│   ├── chart5_before_after_quality.png
│   └── chart6_rating_distributions.png
│
├── study_materials/
│   ├── project_overview.md
│   ├── business_problem.md
│   ├── dataset_column_dictionary.md
│   ├── data_cleaning_explanation.md
│   ├── five_validation_checks.md
│   ├── python_code_explanation.md
│   ├── pandas_beginner_guide.md
│   ├── excel_beginner_guide.md
│   ├── excel_project_walkthrough.md
│   ├── project_end_to_end_explanation.md
│   ├── project_interview_questions.md  ← 25 Q&A for interviews
│   ├── practical_exercises.md
│   └── exercise_answers.md
│
├── README.md           ← This file
├── requirements.txt    ← Python packages needed
└── PROJECT_STATUS.md   ← Execution status of all scripts
```

---

## How to Run the Entire Project

### Step 1: Install requirements
```bash
pip install -r requirements.txt
```

### Step 2: Navigate to project folder
```bash
cd student-survey-data-quality-review
```

### Step 3: Run all scripts in order
```bash
python python/data_generation.py
python python/data_understanding.py
python python/data_validation.py
python python/data_cleaning.py
python python/generate_excel.py
python python/generate_visualizations.py
```

**On Windows**, if you see encoding errors:
```bash
set PYTHONUTF8=1
python python/data_generation.py
```

Or using PowerShell:
```powershell
$env:PYTHONUTF8=1
python python/data_generation.py
```

---

## What You Must Do Manually in Excel

After running all Python scripts:

1. Open `excel/student_survey_analysis.xlsx`
2. Create a Pivot Table for department-wise analysis (Insert → PivotTable)
3. Apply Conditional Formatting to highlight missing values visually
4. Create charts from your Pivot Tables
5. Add slicers for interactive filtering (optional)

Detailed instructions: `study_materials/excel_project_walkthrough.md`

---

## Study Order (Recommended)

1. `study_materials/project_overview.md`
2. `study_materials/business_problem.md`
3. `study_materials/dataset_column_dictionary.md`
4. `study_materials/project_end_to_end_explanation.md`
5. `study_materials/pandas_beginner_guide.md`
6. `study_materials/five_validation_checks.md`
7. `study_materials/data_cleaning_explanation.md`
8. `study_materials/python_code_explanation.md`
9. `study_materials/excel_beginner_guide.md`
10. `study_materials/excel_project_walkthrough.md`
11. `study_materials/practical_exercises.md`
12. `study_materials/exercise_answers.md`
13. `study_materials/project_interview_questions.md`

---

## Technologies Used

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.13 | Main programming language |
| Pandas | 3.0.5 | Data manipulation |
| NumPy | 2.5.2 | Numerical operations |
| Matplotlib | 3.11.1 | Data visualisation |
| openpyxl | 3.1.5 | Excel file generation |
| Microsoft Excel | — | Manual analysis and exploration |
