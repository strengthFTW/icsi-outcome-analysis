-- 1. How do the two workbooks and excluded records compare?
-- Count each source record once per comparison group.
WITH matched AS (
    SELECT s.Record_ID, s.Fertilization_Success AS fertilized,
           s.Usable_Embryo AS usable, u.Record_ID AS retained
    FROM source AS s
    LEFT JOIN updated AS u ON u.Record_ID = s.Record_ID
),
groups AS (
    SELECT 'Source' AS cohort, fertilized, usable FROM matched
    UNION ALL
    SELECT 'Updated', fertilized, usable FROM matched WHERE retained IS NOT NULL
    UNION ALL
    SELECT 'Excluded', fertilized, usable FROM matched WHERE retained IS NULL
)
SELECT cohort, COUNT(*) AS records, SUM(fertilized) AS fertilized,
       SUM(usable) AS usable,
       ROUND(100.0 * AVG(fertilized), 2) AS fertilized_pct,
       ROUND(100.0 * AVG(usable), 2) AS usable_pct
FROM groups
GROUP BY cohort
ORDER BY records DESC;

-- 2. How many excluded rows share an oocyte ID with another source row?
WITH tagged AS (
    SELECT Record_ID, COUNT(*) OVER (PARTITION BY Oocyte_ID) AS occurrences
    FROM source
)
SELECT COUNT(*) AS excluded, SUM(occurrences > 1) AS repeated_id,
       SUM(occurrences = 1) AS unique_id
FROM tagged LEFT JOIN updated USING (Record_ID)
WHERE updated.Record_ID IS NULL;

-- 3. Would keeping the first row for each repeated ID be safe?
WITH repeats AS (
    SELECT Oocyte_ID, COUNT(DISTINCT Fertilization_Success) AS outcomes
    FROM source GROUP BY Oocyte_ID HAVING COUNT(*) > 1
)
SELECT COUNT(*) AS repeated_ids, SUM(outcomes > 1) AS conflicting_flags
FROM repeats;

-- 4. How much did selection times change on matched records?
WITH edits AS (
    SELECT u.Selection_Time_Seconds - s.Selection_Time_Seconds AS delta
    FROM source s JOIN updated u USING (Record_ID)
)
SELECT COUNT(*) AS edits, SUM(delta > 0) AS increases,
       MIN(delta) AS min_change, MAX(delta) AS max_change
FROM edits WHERE delta <> 0;

-- 5. Did all recorded times move inside the workbook's stated range?
SELECT 'Source' AS version, COUNT(*) AS outside_range
FROM source WHERE Selection_Time_Seconds NOT BETWEEN 60 AND 300
UNION ALL
SELECT 'Updated', COUNT(*) FROM updated
WHERE Selection_Time_Seconds NOT BETWEEN 60 AND 300;

-- 6. How many Day 3 grades need an outcome consistency check?
SELECT COUNT(*) AS flagged, COUNT(u.Record_ID) AS retained_ids
FROM source s LEFT JOIN updated u USING (Record_ID)
WHERE s.Fertilization_Success = 0 AND s.Day3_Grade IS NOT NULL;

-- 7. How often does a recorded Day 5 grade coincide with a usable flag?
SELECT Day5_Blastocyst_Grade IS NOT NULL AS grade_present,
       COUNT(*) AS records, SUM(Usable_Embryo) AS usable
FROM source GROUP BY grade_present ORDER BY grade_present;

-- 8. How does the denominator affect the reported usable embryo rate?
SELECT ROUND(100.0 * AVG(Usable_Embryo), 2) AS all_records_pct,
       ROUND(100.0 * AVG(CASE WHEN Fertilization_Success = 1
                              THEN Usable_Embryo END), 2) AS fertilized_only_pct
FROM source;

-- 9. Were exclusions concentrated in a particular quarter?
SELECT s.period, COUNT(*) AS records, COUNT(*) - COUNT(u.Record_ID) AS excluded,
       ROUND(100.0 * (COUNT(*) - COUNT(u.Record_ID)) / COUNT(*), 2) AS excluded_pct
FROM source s LEFT JOIN updated u USING (Record_ID)
GROUP BY s.period ORDER BY s.period;
