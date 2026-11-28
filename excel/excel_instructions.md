# Excel Instructions
## Detailed Guide for Working with Student Survey Data in Excel

## 1. Importing CSV Files into Excel

### Method A: Open Directly
1. Go to File → Open → Browse
2. Change file type to "All Files (*.*)"
3. Navigate to `data/raw_student_survey.csv`
4. Click Open
5. If the Text Import Wizard appears: select "Delimited" → Next → check "Comma" → Finish

### Method B: Data → Get Data
1. Open a blank Excel workbook
2. Go to Data tab → Get Data → From File → From Text/CSV
3. Navigate to the CSV file → Import
4. Click "Load" to load the data into a new sheet

---

## 2. Identifying Missing Values

### Formula Method
- Empty/blank cells in Excel = missing values
- Use: `=COUNTBLANK(B5:B154)` to count blanks in a column
- Use: `=IF(B5="","Missing","OK")` to flag individual cells

### Visual Method (Conditional Formatting)
1. Select the range you want to check (e.g., B5:B154)
2. Home → Conditional Formatting → New Rule
3. Select "Format only cells that contain" → "Blanks"
4. Set fill colour to orange or red → OK
5. All blank cells are highlighted

---

## 3. Finding and Removing Duplicates

### Finding
- Home → Conditional Formatting → Highlight Cells → Duplicate Values
- Or use: `=COUNTIF($A$5:$A$154,A5)>1` (returns TRUE for duplicates)

### Removing
1. Select all data (Ctrl+A)
2. Data → Remove Duplicates
3. Select the columns to check (all columns for full-row duplicates)
4. Click OK
5. Excel shows how many duplicates were removed

---

## 4. Applying Filters

1. Click anywhere in your data
2. Data → Filter (or Ctrl+Shift+L)
3. Dropdown arrows appear on column headers
4. Click a dropdown to filter that column
5. Deselect "Select All" → check the value you want to see
6. Click OK

---

## 5. Using Conditional Formatting for Ratings

To highlight invalid Teaching_Rating values (< 1 or > 5):
1. Select the Teaching_Rating column (H5:H154)
2. Home → Conditional Formatting → New Rule
3. Use a formula: `=OR(H5<1,H5>5)`
4. Set red fill → OK

---

## 6. Standardising Category Names in Excel

### For a single cell:
`=TRIM(PROPER(D5))` — removes spaces AND converts to Title Case

### For the full column (replace inconsistent values):
1. Use Find & Replace (Ctrl+H)
2. Find: `CS` → Replace with: `Computer Science` → Replace All
3. Find: `ISE` → Replace with: `Information Science` → Replace All
4. Repeat for all variations

---

## 7. Creating a Summary Table

| Formula | Purpose |
|---------|---------|
| `=COUNTA(A5:A154)` | Total non-blank rows |
| `=COUNTBLANK(B5:B154)` | Missing values in a column |
| `=COUNTIF(D5:D154,"Computer Science")` | Count by category |
| `=AVERAGE(H5:H154)` | Average rating |
| `=MEDIAN(H5:H154)` | Median rating |
| `=MIN(H5:H154)` | Minimum rating |
| `=MAX(H5:H154)` | Maximum rating |

---

## 8. Creating a Pivot Table

1. Click inside your clean data
2. Insert → PivotTable → New Worksheet → OK
3. Drag fields to build your summary:
   - **Rows**: Department
   - **Values**: Teaching_Rating (set to Average)
4. Result: Average teaching rating for each department

---

## 9. Creating a Chart from Data

1. Select your summary data (category + values)
2. Insert → Charts → choose type:
   - **Bar/Column**: comparisons between categories
   - **Pie**: proportions of a whole
   - **Line**: trends over time
3. Add title, axis labels

---

## Excel Formula Reference Card

| Formula | Syntax | Example | What it returns |
|---------|--------|---------|----------------|
| COUNT | `=COUNT(range)` | `=COUNT(H5:H154)` | Count of number cells |
| COUNTA | `=COUNTA(range)` | `=COUNTA(A5:A154)` | Count of non-empty cells |
| COUNTBLANK | `=COUNTBLANK(range)` | `=COUNTBLANK(B5:B154)` | Count of blank cells |
| COUNTIF | `=COUNTIF(range,criteria)` | `=COUNTIF(D5:D154,"CS")` | Count cells matching criteria |
| IF | `=IF(condition,true,false)` | `=IF(H5>5,"Invalid","OK")` | Conditional result |
| TRIM | `=TRIM(cell)` | `=TRIM(D5)` | Remove extra spaces |
| PROPER | `=PROPER(cell)` | `=PROPER(D5)` | Title Case conversion |
| AVERAGE | `=AVERAGE(range)` | `=AVERAGE(H5:H154)` | Arithmetic mean |
| MEDIAN | `=MEDIAN(range)` | `=MEDIAN(H5:H154)` | Middle value |
| MIN | `=MIN(range)` | `=MIN(H5:H154)` | Smallest value |
| MAX | `=MAX(range)` | `=MAX(H5:H154)` | Largest value |
| AVERAGEIF | `=AVERAGEIF(range,criteria,avg_range)` | `=AVERAGEIF(D:D,"Mechanical",H:H)` | Average for one category |
