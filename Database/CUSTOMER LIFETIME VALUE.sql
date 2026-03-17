/* CUSTOMER LIFETIME VALUE (without invoice)
   LTV is calculated as net sales per customer and number of active purchase months
   Net equals total sales minus total returns
   Active months represent distinct year and month combinations where the customer was active
*/
WITH net_fact AS (
  SELECT fs.customer_key, fs.date_id, fs.total_amount AS amt
  FROM dwh.fact_sales fs
  UNION ALL
  SELECT fr.customer_key, fr.date_id, -fr.return_total_amount AS amt
  FROM dwh.fact_returns fr
),
net_with_date AS (
  SELECT
    nf.customer_key,
    nf.amt,
    dd.year,
    dd.month
  FROM net_fact nf
  JOIN dwh.dim_date dd ON dd.date_id = nf.date_id
)
SELECT
  dc.customer_id,
  ROUND(SUM(nwd.amt), 2) AS lifetime_value,
  COUNT(DISTINCT (nwd.year, nwd.month)) AS active_months,
  ROUND(AVG(nwd.amt) FILTER (WHERE nwd.amt > 0), 2) AS avg_positive_line_value
FROM net_with_date nwd
JOIN dwh.dim_customer dc ON dc.customer_key = nwd.customer_key
GROUP BY dc.customer_id
ORDER BY lifetime_value DESC, active_months DESC