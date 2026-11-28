# Data Quality Summary Report
## Student Survey Data Quality Review Project

> [!NOTE]
> **SYNTHETIC DATA**: All 150 records are computer-generated for learning purposes only. No real student information is used.

---

## Before and After Comparison

| Metric | Before Cleaning | After Cleaning |
|--------|----------------|----------------|
| Total Records | 150 | 138 (clean) + 8 (flagged) |
| Duplicate Rows | 4 | 0 |
| Missing Cells | 15 | 2 (Response_Date only) |
| Inconsistent Dept Labels | 10 | 0 |
| Inconsistent Satisfaction Labels | 8 | 0 |
| Invalid Ratings (out of 1–5) | 8 cells | 0 (moved to flagged) |
| Non-standard Date Formats | 4 | 0 (corrected) |
| Unparseable Dates | 1 | 1 (flagged) |

---

## Check 1: Missing Values

**Total missing cells found: 15 across 9 columns**

| Column | Missing Count | Missing % | Action Taken |
|--------|-------------|-----------|-------------|
| Age | 1 | 0.67% | Filled with median (21.0) |
| Gender | 2 | 1.33% | Filled with mode (Male) |
| Department | 1 | 0.67% | Filled with mode (Electronics) |
| Year_of_Study | 2 | 1.33% | Filled with mode (3.0) |
| Satisfaction_Level | 2 | 1.33% | Filled with mode (Satisfied) |
| Course_Feedback | 2 | 1.33% | Filled with 'Not Provided' |
| Teaching_Rating | 2 | 1.33% | Filled with median (3.0) |
| Campus_Facilities_Rating | 2 | 1.33% | Filled with median (3.0) |
| Response_Date | 1 | 0.67% | Left missing (cannot invent dates) |

> [!IMPORTANT]
> Missing values in `Response_Date` were left blank intentionally. We cannot fabricate dates.

---

## Check 2: Duplicate Records

**4 exact duplicate rows found and removed.**

| Original Row | Student ID | Action |
|-------------|-----------|--------|
| Row 120 | STU0021 | Removed (duplicate of row 20) |
| Row 121 | STU0041 | Removed (duplicate of row 40) |
| Row 122 | STU0061 | Removed (duplicate of row 60) |
| Row 124 | STU0101 | Removed (duplicate of row 100) |

The first occurrence of each duplicate was retained.

---

## Check 3: Category Consistency

**Department — 10 inconsistent labels standardised:**

| Raw Value | Standardised To |
|-----------|----------------|
| `computer science` | Computer Science |
| `COMPUTER SCIENCE` | Computer Science |
| `CS` | Computer Science |
| `information science` | Information Science |
| `ISE` | Information Science |
| `Information science` | Information Science |
| `electronics` | Electronics |
| `ECE` | Electronics |
| `mechanical ` (trailing space) | Mechanical |
| `CIVIL` | Civil |

**Satisfaction Level — 8 inconsistent labels standardised:**

| Raw Value | Standardised To |
|-----------|----------------|
| `very satisfied` | Very Satisfied |
| `SATISFIED` | Satisfied |
| `satisfied ` | Satisfied |
| `Neutral ` | Neutral |
| `dissatisfied` | Dissatisfied |
| `Very Dissatisfied ` | Very Dissatisfied |
| `Neutal` (typo) | Neutral |
| `Satisfd` (abbreviation) | Satisfied |

---

## Check 4: Date Format Issues

**5 non-standard dates detected:**

| Row | Raw Value | Format | Corrected To | Status |
|-----|-----------|--------|-------------|--------|
| 9 | `28-11-2024` | DD-MM-YYYY | 2024-11-28 | ✓ Corrected |
| 23 | `11/15/2024` | MM/DD/YYYY | 2024-11-15 | ✓ Corrected |
| 37 | `2024.07.20` | YYYY.MM.DD | 2024-07-20 | ✓ Corrected |
| 51 | `20-Aug-2024` | DD-Mon-YYYY | 2024-08-20 | ✓ Corrected |
| 65 | `InvalidDate` | None | — | ✗ Flagged |

---

## Check 5: Invalid Rating Values

**8 invalid rating cells found — all flagged (not guessed):**

| Student ID | Teaching_Rating | Campus_Rating | Issue |
|-----------|----------------|---------------|-------|
| STU0004 | **0** | 3 | Rating below minimum (1) |
| STU0017 | **6** | 5 | Rating above maximum (5) |
| STU0030 | 5 | **0** | Rating below minimum (1) |
| STU0043 | 2 | **7** | Rating above maximum (5) |
| STU0057 | **-1** | 1 | Negative rating |
| STU0071 | 1 | **10** | Rating way above maximum |
| STU0084 | **99** | 3 | Clearly incorrect value |
| STU0098 | 5 | **-2** | Negative rating |

> [!CAUTION]
> These 8 records were moved to `rejected_or_flagged_records.csv`. We cannot safely guess the intended rating value.

---

## Final Dataset Status

```
Raw Dataset               : 150 rows
  - Duplicates removed    :   4 rows
  - Invalid ratings flagged:  8 rows
                           ─────────
Cleaned Dataset           : 138 rows  → cleaned_student_survey.csv
Flagged Dataset           :   8 rows  → rejected_or_flagged_records.csv
```

**Cleaned dataset verification:**
- Invalid ratings remaining: **0**
- Missing values remaining: **2** (Response_Date only — acceptable)
- All departments: exactly 5 valid categories
- All satisfaction levels: exactly 5 valid categories
