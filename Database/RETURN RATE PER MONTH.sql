/* RETURN RATE PER MONTH
   Return rate calculated as absolute return amount divided by total sales plus return amount
*/
WITH sales_m AS (
  SELECT dd.year, dd.month, SUM(fs.total_amount) AS sales_amount
  FROM dwh.fact_sales fs
  JOIN dwh.dim_date dd ON dd.date_id = fs.date_id
  GROUP BY dd.year, dd.month
),
returns_m AS (
  SELECT dd.year, dd.month, SUM(fr.return_total_amount) AS returns_amount
  FROM dwh.fact_returns fr
  JOIN dwh.dim_date dd ON dd.date_id = fr.date_id
  GROUP BY dd.year, dd.month
)
SELECT
  COALESCE(s.year, r.year)   AS year,
  COALESCE(s.month, r.month) AS month,
  COALESCE(s.sales_amount, 0)   AS sales_amount,
  COALESCE(r.returns_amount, 0) AS returns_amount,
  CASE
    WHEN COALESCE(s.sales_amount,0) + COALESCE(r.returns_amount,0) = 0 THEN 0
    ELSE ROUND(
	  100 * COALESCE(r.returns_amount,0)
	  / NULLIF(COALESCE(s.sales_amount,0) + COALESCE(r.returns_amount,0), 0)
	, 2)
  END AS return_rate_pct
FROM sales_m s
FULL OUTER JOIN returns_m r
  ON r.year = s.year AND r.month = s.month
ORDER BY year, month;
