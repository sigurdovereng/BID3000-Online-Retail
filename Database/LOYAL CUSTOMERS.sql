/* LOYAL CUSTOMERS (without invoice)
   Criteria
   - At least 3 distinct active months in the last 12 months
   - No returns during the same period (NOT EXISTS)
*/
WITH last_date AS (
  -- Find the latest date from either sales or returns
  SELECT MAX(dd.full_date) AS maxd
  FROM (
    SELECT date_id FROM dwh.fact_sales
    UNION
    SELECT date_id FROM dwh.fact_returns
  ) x
  JOIN dwh.dim_date dd ON dd.date_id = x.date_id
),
period AS (
  SELECT (SELECT maxd FROM last_date) - INTERVAL '12 months' AS start_d,
         (SELECT maxd FROM last_date)                         AS end_d
),
sales_12 AS (
  -- Sales transactions within the last 12 months
  SELECT fs.customer_key, dd.year, dd.month
  FROM dwh.fact_sales fs
  JOIN dwh.dim_date dd ON dd.date_id = fs.date_id
  WHERE dd.full_date BETWEEN (SELECT start_d FROM period) AND (SELECT end_d FROM period)
),
returns_12 AS (
  -- Customers who had returns within the same period
  SELECT DISTINCT fr.customer_key
  FROM dwh.fact_returns fr
  JOIN dwh.dim_date dd ON dd.date_id = fr.date_id
  WHERE dd.full_date BETWEEN (SELECT start_d FROM period) AND (SELECT end_d FROM period)
)
SELECT
  dc.customer_id,
  COUNT(DISTINCT (s.year, s.month)) AS active_months,
  COUNT(*) AS purchase_lines_in_period
FROM sales_12 s
JOIN dwh.dim_customer dc ON dc.customer_key = s.customer_key
WHERE NOT EXISTS (
  -- Exclude customers who have any returns
  SELECT 1
  FROM returns_12 r
  WHERE r.customer_key = s.customer_key
)
GROUP BY dc.customer_id
HAVING COUNT(DISTINCT (s.year, s.month)) >= 3
ORDER BY active_months DESC, purchase_lines_in_period DESC, dc.customer_id;