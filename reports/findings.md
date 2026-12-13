# What changed between the two workbooks?

## 1. The records included in the calculation changed

![Outcome rates for both workbook versions](figures/rates.png)

All 1,111 retained IDs kept the same two outcome flags. Among the 104 omitted records, 71 had fertilization marked successful (68.27%). That share was higher than the 58.96% among retained records, which explains why the overall rate fell after the update.

Only 18 omitted rows shared an oocyte ID with another source row. The other 86 had unique oocyte IDs. Of the 18 repeated IDs, nine had conflicting fertilization flags. Keeping the first row by default could change the result. Review those conflicts against the original records and log a reason for each exclusion.

## 2. Exclusions occurred throughout the extract

![Percentage of records absent from the update by source quarter](figures/exclusions.png)

The excluded share ranged from 6.33% (10 of 158) in Q2 2024 to 9.73% (18 of 185) in Q1 2025. All seven quarters had exclusions. Review the rules applied across the workbook before investigating individual months.

The first and last quarters are partial. Twelve dates fall after the workbook dictionary's end date of October 23, 2025. The chart keeps the recorded dates for reconciliation. Confirm the reporting window before comparing periods.

## 3. Selection times changed even when outcomes stayed the same

![Distribution of increases in recorded selection time](figures/edits.png)

Of 1,111 matched records, 22 had different selection times. Every change was an increase of 5 to 25 seconds, with a median increase of 13.5 seconds. These are edits to existing records. They do not measure a change in staff performance.

The workbook dictionary specifies 60 to 300 seconds. There were 27 values outside that range in the source and 25 in the update. Preserve the original times and record the correction rule before using them in operational reporting.

## 4. The denominator changes the question

| Question | Calculation | Rate |
|---|---:|---:|
| What share of all original records had the usable flag? | 290 / 1,215 | 23.87% |
| What share of records with successful fertilization had the usable flag? | 290 / 726 | 39.94% |

The dashboard uses the first definition. Label the denominator on every report so readers can compare like with like.

A Day 5 grade was present on 385 records, of which 290 had the usable flag. Grade presence alone would overcount that outcome by 95. Separately, 12 source records had a Day 3 grade alongside a negative fertilization flag. Ask the data owner to reconcile those fields before using grades to report development stages.
