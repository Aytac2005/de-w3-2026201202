WITH s AS (
  SELECT d.month, i.title, SUM(f.revenue) AS rev
  FROM fact_event f
  JOIN dim_item i ON i.item_key = f.item_key
  JOIN dim_date d ON d.date_key = f.date_key
  GROUP BY d.month, i.title
),
r AS (
  SELECT month, title, rev,
         DENSE_RANK() OVER (PARTITION BY month ORDER BY rev DESC) AS rk
  FROM s
)
SELECT month, title, rev, rk
FROM r
WHERE rk <= 3
ORDER BY month, rk;