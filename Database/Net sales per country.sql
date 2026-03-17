/* Net sales per country */
WITH net_fact AS (
  SELECT fs.country_id, fs.total_amount AS amt FROM dwh.fact_sales fs
  UNION ALL
  SELECT fr.country_id, -fr.return_total_amount AS amt FROM dwh.fact_returns fr
)
SELECT
  COALESCE(dc.country_name, 'ALL COUNTRIES') AS country_name,
  ROUND(SUM(nf.amt), 2) AS net_sales
FROM net_fact nf
LEFT JOIN dwh.dim_country dc ON dc.country_id = nf.country_id
GROUP BY ROLLUP (dc.country_name)
ORDER BY CASE WHEN dc.country_name IS NULL THEN 1 ELSE 0 END, net_sales DESC;