# Final Findings Report
## Student Survey Data Quality Review Project

> **SYNTHETIC DATA DISCLAIMER**: All 150 survey records used in this project are computer-generated for learning purposes. This dataset does not represent real students or any real institution.

---

## 1. Project Objective

A college collects student satisfaction survey responses each semester. Before analysing the responses, the data team must check for quality issues, clean the dataset, and prepare a reliable version for analysis.

**The objective of this project** is to:
- Understand what data quality problems look like in a real survey dataset
- Perform systematic five-check validation
- Apply justified cleaning methods
- Produce a clean, analysis-ready dataset
- Document every change made to the data

---

## 2. Dataset Description

| Property | Value |
|----------|-------|
| Dataset name | raw_student_survey.csv |
| Number of records | 150 synthetic responses |
| Number of columns | 10 |
| Data type | Synthetic (computer-generated) |
| Time period | January 2024 – December 2025 |
| Departments covered | Computer Science, Information Science, Electronics, Mechanical, Civil |

### Columns
| Column | Type | Description |
|--------|------|-------------|
| Student_ID | Text | Unique ID, format STU0001–STU0154 |
| Age | Integer | Student age (expected: 18–25) |
| Gender | Category | Male / Female / Other |
| Department | Category | 5 engineering departments |
| Year_of_Study | Integer | 1st to 4th year |
| Satisfaction_Level | Category | 5-point satisfaction scale |
| Course_Feedback | Text | Open-text course comment |
| Teaching_Rating | Integer | 1 (worst) to 5 (best) |
| Campus_Facilities_Rating | Integer | 1 (worst) to 5 (best) |
| Response_Date | Date | YYYY-MM-DD format |

---

## 3. Data Quality Problems Discovered

### Summary Table

| Problem Type | Count Found | Severity |
|-------------|------------|---------|
| Missing values | 15 cells across 9 columns | Medium |
| Duplicate records | 4 exact row duplicates | Medium |
| Inconsistent department labels | 10 rows | Medium |
| Inconsistent satisfaction labels | 8 rows | Medium |
| Non-standard date formats | 4 rows | Low |
| Completely unparseable dates | 1 row | Low |
| Invalid rating values (out of 1–5) | 8 cells | High |

### Key Observations
1. **Missing values were spread across most columns** — typical in survey data where respondents skip questions
2. **Department labels had 10 different variations** of 5 intended values, showing the need for data entry standardisation
3. **8 rating values were completely invalid** (negatives, zeros, 99) — these cannot be corrected without guessing
4. **4 duplicate records** were exact copies, suggesting the survey was submitted twice by some students
5. **Date formats were inconsistent** — 4 different formats were used, one was completely unparseable

---

## 4. Five Validation Checks Performed

### CHECK 1: Missing Values
- **Tool used**: `df.isnull().sum()`
- **Finding**: 15 missing cells in 9 out of 10 columns (Response_Date was missing 1 cell)
- **Decision**: Fill numerical missing values with median; fill categorical with mode; leave dates missing

### CHECK 2: Duplicate Records
- **Tool used**: `df.duplicated()`
- **Finding**: 4 exact duplicate rows
- **Decision**: Keep first occurrence; remove copies using `drop_duplicates(keep='first')`

### CHECK 3: Category Consistency
- **Tool used**: `df["column"].unique()` and value_counts()
- **Finding**: 10 inconsistent department names (CS, ISE, ECE, lowercase, uppercase); 8 inconsistent satisfaction labels (typos, spaces, abbreviations)
- **Decision**: Map all variants to standard names using a documented dictionary

### CHECK 4: Data Type and Format Validation
- **Tool used**: `df.dtypes`, regex matching, `datetime.strptime()`
- **Finding**: 4 non-standard date formats; 1 unparseable date; all numeric columns were correctly typed
- **Decision**: Convert parseable dates to YYYY-MM-DD; flag unparseable date

### CHECK 5: Valid Value and Range Check
- **Tool used**: Boolean masks with `pd.to_numeric()`
- **Finding**: 8 rating values outside 1–5 range (values: 0, -1, -2, 6, 7, 10, 99)
- **Decision**: Flag these records; do NOT guess the correct value; move to flagged file

---

## 5. Cleaning Methods Applied

| Step | Method | Justification |
|------|--------|---------------|
| Remove duplicates | `drop_duplicates(keep='first')` | Exact copies provide no additional information |
| Fill numeric missing | Column median | Median is not affected by outliers (unlike mean) |
| Fill category missing | Column mode | Mode = most representative value for categories |
| Fill text missing | "Not Provided" | Transparent placeholder; never hides the fact data is missing |
| Standardise categories | Mapping dictionary | Fully documented; every mapping is explicit and reversible |
| Correct date formats | Multi-format parser | Only corrected when the intended date was unambiguous |
| Flag invalid ratings | Add `Data_Issue_Flag` column | Cannot guess intended value; transparency is essential |

---

## 6. Before-and-After Comparison

| Dataset | Records | Missing Cells | Invalid Ratings | Duplicate Rows |
|---------|---------|--------------|----------------|---------------|
| Raw | 150 | 15 | 8 | 4 |
| Cleaned | 138 | 2 (dates only) | 0 | 0 |
| Flagged | 8 | — | 8 | — |

**Data retained**: 138/150 = **92%** of records are clean and analysis-ready.
**Data flagged**: 8/150 = **5.3%** could not be safely corrected.
**Duplicates removed**: 4/150 = **2.7%** were exact copies.

---

## 7. Actual Observations

Based on the actual execution of the cleaning pipeline:

1. **The dataset was 92% usable** — a realistic result for survey data
2. **Category standardisation was the most impactful step** — 18 category labels were corrected across department and satisfaction columns
3. **The Teaching_Rating column had the most extreme outliers** — values of 99 and -1 were clearly data entry errors, not meaningful responses
4. **Missing values were relatively low** — most columns had under 2% missing data, which is typical for well-designed surveys
5. **Duplicate detection removed 4 rows** — meaning the same student submitted the survey twice under those Student IDs
6. **Response_Date** had 2 remaining missing values after cleaning — these were left intentionally to maintain data integrity

---

## 8. Limitations

1. **Synthetic data** — The dataset does not reflect real student opinions. No conclusions about actual student satisfaction can be drawn.
2. **Flagged records lost** — 8 records with invalid ratings were removed from the main cleaned file. If those ratings are important, the original entries would need to be verified manually.
3. **Missing department in one record** — Was filled with the mode (most common department), which may not reflect the actual student's department.
4. **No temporal analysis** — While dates were standardised, we did not analyse trends over time.
5. **Course_Feedback not analysed** — Text analysis (NLP) of the feedback column is out of scope for this data quality review.

---

## 9. Conclusion

This project demonstrated a complete data quality review lifecycle:

**Data collected → Problems identified → Cleaning applied → Quality verified → Report produced**

Key takeaways:
- **Raw data always has quality issues** — real-world data is never perfectly clean
- **Document every change** — a data analyst must be transparent about what was changed and why
- **Never silently delete data** — flagged records are saved separately, not discarded
- **Median beats mean for filling missing values** — median is resistant to the extreme outliers (like the rating of 99) in this dataset
- **Category standardisation needs a mapping dictionary** — ad hoc fixes create new inconsistencies

The cleaned dataset (138 records) is ready for further analysis such as department-wise satisfaction comparison, rating trend analysis, or student feedback categorisation.

---

*Report generated on: 2026-11-28*
*Project: Student Survey Data Quality Review*
*All data: Synthetic practice dataset*
