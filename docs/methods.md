# Data and workflow

The analysis compares two existing Excel exports. It treats each record as one observation. The updated workbook is an input, so the comparison never overwrites either export.

```mermaid
flowchart TD
    A[Original workbook] --> C[Validate IDs and outcomes in pandas]
    B[Updated workbook] --> C
    C --> D[Match records in SQLite]
    D --> E[Reconcile totals against pandas]
    E --> F[Summary CSV and charts]
    F -. Fixed snapshot .-> G[Power BI]
```

## Field guide

| Field | How it is used |
|---|---|
| Record_ID | Trim whitespace and require one unique, nonempty key per workbook. Match versions on this key. |
| Oocyte_ID | Flag repeated values in the source. Retain every record for reconciliation. |
| Selection_Date | Assign source records to calendar quarters. The workbook dictionary lists May 1, 2024 through October 23, 2025. |
| Selection_Time_Seconds | Subtract the original value from the updated value on matched IDs. The workbook's 60–300 second range is a data check. |
| Fertilization_Success and Usable_Embryo | Require complete binary values. Divide the sum of each flag by the group size. |
| Day3_Grade and Day5_Blastocyst_Grade | Check whether a grade was recorded. Missing grades remain missing. |
| Total_Motility_Percent, Progressive_Motility_Percent and Normal_Morphology_Percent | Summarize distributions in the exploratory notebook only. |

## Reconciliation

The [Python script](../src/analysis.py) rejects unknown updated IDs and changed outcome flags before running [nine SQL queries](../sql/comparison.sql). SQL partitions source records by whether the ID appears in the update. Check that the two groups add to the original count and both outcome totals.

Power BI stores two aggregate rows. Its cards sum the counts before calculating rates. The original workbook totals can therefore be recovered without counting the same record twice. The report does not refresh automatically when the script runs.

The [notebook](../notebooks/exploration.ipynb) explores distributions in the updated workbook separately. Its comparisons describe this extract and cannot establish treatment effects.

## Reading list

The following links come from the original project research tracker. The reported numbers come entirely from the workbook comparison.

- [www.researchgate.net · 390658988](https://www.researchgate.net/publication/390658988)
- [www.sciencedirect.com · S0015028223005332](https://www.sciencedirect.com/science/article/pii/S0015028223005332)
- [www.mdpi.com · 556](https://www.mdpi.com/2079-7737/14/5/556)
- [onlinelibrary.wiley.com · 8165541](https://onlinelibrary.wiley.com/doi/full/10.1155/and/8165541)
- [link.springer.com · s12958-024-01239-1](https://link.springer.com/article/10.1186/s12958-024-01239-1)
- [pmc.ncbi.nlm.nih.gov · ](https://pmc.ncbi.nlm.nih.gov/articles/PMC11491204/)
- [www.sciencedirect.com · S2949829525002293](https://www.sciencedirect.com/science/article/pii/S2949829525002293)
- [www.nature.com · s41585-021-00465-1](https://www.nature.com/articles/s41585-021-00465-1)
- [www.proquest.com · openview](https://www.proquest.com/openview/b98ad117a87aa5339737c2174bbaaf6b/1)
- [www.nature.com · s41585-021-00472-2](https://www.nature.com/articles/s41585-021-00472-2)
