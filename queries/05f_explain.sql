EXPLAIN ANALYZE
WITH scd2 AS (
  SELECT dp.branch, SUM(f.revenue) AS rev_scd2
  FROM fact_event f
  JOIN dim_person dp ON dp.person_key = f.person_key
  GROUP BY dp.branch
),
scd1 AS (
  SELECT cur.branch, SUM(f.revenue) AS rev_scd1
  FROM fact_event f
  JOIN dim_person dp ON dp.person_key = f.person_key
  JOIN dim_person cur ON cur.person_id = dp.person_id AND cur.is_current
  GROUP BY cur.branch
)
SELECT COALESCE(a.branch, b.branch) AS branch,
       a.rev_scd2, b.rev_scd1,
       a.rev_scd2 - b.rev_scd1 AS diff
FROM scd2 a
FULL JOIN scd1 b ON a.branch = b.branch
ORDER BY branch;