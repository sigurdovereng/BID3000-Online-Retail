/* Monthly net sales and year-over-year percentage change */
WITH net AS (
  SELECT fs.date_id, fs.total_amount AS amt FROM dwh.fact_sales fs
  UNION ALL
  SELECT fr.date_id, -fr.return_total_amount FROM dwh.fact_returns fr
),
m AS (
  SELECT
    dd.year,
    dd.month,
    SUM(n.amt) AS net_sales
  FROM net n
  JOIN dwh.dim_date dd ON dd.date_id = n.date_id
  GROUP BY dd.year, dd.month
)
SELECT
  year,
  month,
  ROUND(net_sales, 2) AS net_sales,
  ROUND(
    100 * (net_sales - LAG(net_sales, 12) OVER (ORDER BY year, month))
      / NULLIF(LAG(net_sales, 12) OVER (ORDER BY year, month), 0), 2
  ) AS yoy_pct
FROM m
ORDER BY year, month;