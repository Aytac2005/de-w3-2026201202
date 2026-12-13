WITH m AS (
  SELECT b.branch_name, d.month, f.revenue
  FROM fact_event f
  JOIN dim_branch b ON b.branch_key = f.branch_key
  JOIN dim_date d ON d.date_key = f.date_key
)
SELECT branch_name, month, COUNT(*) AS events, SUM(revenue) AS revenue
FROM m
GROUP BY branch_name, month
ORDER BY branch_name, month;