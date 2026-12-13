# ICSI outcome analysis

**Why did the reported fertilization rate fall from 59.75% to 58.96% after an Excel workbook update?**

I matched 1,215 original records against 1,111 updated records using Python and SQL. Every shared record kept the same outcome flags. The difference came from the **104 records absent from the update**.

[Power BI report](dashboard/OutcomeReview.pbix) · [Nine SQL questions](sql/comparison.sql) · [Python analysis](src/analysis.py) · [Findings and charts](reports/findings.md)

## Power BI dashboard

[![Power BI dashboard showing 1,215 records, a 59.75% fertilization rate and a 23.87% usable embryo rate](dashboard/Dashboard_Preview.png)](dashboard/Dashboard_Preview.png)

The dashboard opens with all original records. Select **Updated** or **Excluded** to compare the two groups. Three DAX measures calculate the record count and both outcome rates.

## What changed

| Group | Records | Fertilization recorded | Usable embryo recorded |
|---|---:|---:|---:|
| Original workbook | 1,215 | 726 (59.75%) | 290 (23.87%) |
| Retained in the update | 1,111 | 655 (58.96%) | 263 (23.67%) |
| Excluded from the update | 104 | 71 (68.27%) | 27 (25.96%) |

The excluded group had a higher recorded fertilization rate than the retained group. Only 18 of the 104 excluded records shared an oocyte ID with another row, so repeated IDs alone cannot explain the reduction.

**Recommendation:** Record a reason for each exclusion and show the denominator alongside each rate. The workbooks cannot establish why records were removed or whether treatment outcomes changed.

## How I checked the results

- **Python and pandas** validated record IDs and binary flags, compared selection times and checked SQL totals independently.
- **SQLite** used joins, grouping and a window function to investigate exclusions, conflicting records, grade completeness and quarterly patterns.
- **Matplotlib** visualized [outcome rates](reports/figures/rates.png), [quarterly exclusions](reports/figures/exclusions.png) and [selection time edits](reports/figures/edits.png).

This is a reporting case study using intracytoplasmic sperm injection (ICSI) records. Each percentage describes records in the selected group. It cannot be interpreted as a patient-level pregnancy rate.

## Explore the project

- [Exploratory notebook](notebooks/exploration.ipynb) compares selection times and recorded characteristics across outcome groups.
- [Workflow and field guide](docs/methods.md) explains the inputs, checks and dashboard calculations.

## Run the analysis

The [summary CSV](reports/summary.csv), charts and Power BI snapshot are available without the private workbooks. To reproduce the analysis, place authorized copies of both Excel files in a local folder named `DataSet`.

- `Sperm_Selection_Dataset_DA.xlsx` — sheet `ICSI_Data`
- `Sperm_Selection_Updated.xlsx` — sheet `Sheet1`

```bash
python -m pip install -r requirements.txt
python src/analysis.py
```

The script runs all nine queries in memory, prints aggregate results and recreates the CSV and charts. The Power BI snapshot is separate. The repository excludes individual records and identifiers.
