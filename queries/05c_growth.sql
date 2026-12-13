WITH m AS (
  SELECT b.branch_name, d.month, SUM(f.revenue) AS rev
  FROM fact_event f
  JOIN dim_branch b ON b.branch_key = f.branch_key
  JOIN dim_date d ON d.date_key = f.date_key
  GROUP BY b.branch_name, d.month
)
SELECT branch_name, month, rev,
       LAG(rev) OVER (PARTITION BY branch_name ORDER BY month) AS prev_rev,
       ROUND(100.0 * (rev - LAG(rev) OVER (PARTITION BY branch_name ORDER BY month))
             / NULLIF(LAG(rev) OVER (PARTITION BY branch_name ORDER BY month), 0), 2) AS growth_pct
FROM m
ORDER BY branch_name, month;