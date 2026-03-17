/* TOP 10 PRODUCTS PER COUNTRY – NET SALES (sales minus returns)
   Products are ranked within each country by total net sales
   Only products with positive net sales are included
*/
WITH net_fact AS (
  SELECT fs.product_id, fs.country_id, fs.total_amount AS amt
  FROM dwh.fact_sales fs
  UNION ALL
  SELECT fr.product_id, fr.country_id, -fr.return_total_amount AS amt
  FROM dwh.fact_returns fr
),
agg AS (
  SELECT nf.country_id, nf.product_id, SUM(nf.amt) AS net_sales
  FROM net_fact nf
  GROUP BY nf.country_id, nf.product_id
),
ranked AS (
  SELECT
    a.country_id,
    a.product_id,
    a.net_sales,
    ROW_NUMBER() OVER (
      PARTITION BY a.country_id
      ORDER BY a.net_sales DESC, a.product_id
    ) AS rn
  FROM agg a
)
SELECT
  c.country_name,
  p.product_id,
  p.stock_code,
  p.description AS product,
  ROUND(r.net_sales, 2) AS net_sales,
  r.rn AS rank_in_country
FROM ranked r
JOIN dwh.dim_country c ON c.country_id = r.country_id
JOIN dwh.dim_product p ON p.product_id  = r.product_id
WHERE r.net_sales > 0
  AND r.rn <= 10
ORDER BY c.country_name, r.rn;