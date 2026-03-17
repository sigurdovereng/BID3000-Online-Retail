"""
WINDOW FUNCTIONS ANALYSIS

This analysis shows the top 10 best-selling products (net revenue = sales − returns)
per country using the window function ROW_NUMBER().

The SQL query combines sales and returns into a CTE (net_fact),
then aggregates net revenue per product and country (agg),
and ranks the products within each country by total revenue (ranked).

The window function ROW_NUMBER() PARTITION BY country_id ORDER BY net_sales DESC
assigns a unique ranking within each country, allowing us to retrieve the top 10
products per market.

This is a clear example of using window functions in analytical SQL.
"""

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from utils import run_query
import matplotlib
matplotlib.use("TkAgg")

# 1. SQL-query (inline)
query = """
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
  COALESCE(
    p.category,
    CASE
      WHEN p.description ILIKE '%gift%' THEN 'Gift'
      WHEN p.description ILIKE '%set%'  THEN 'Set'
      WHEN p.description ILIKE '%pack%' THEN 'Pack'
      WHEN p.description ILIKE '%card%' THEN 'Card'
      ELSE 'General'
    END
  ) AS category,
  ROUND(r.net_sales, 2) AS net_sales,
  r.rn AS rank_in_country
FROM ranked r
JOIN dwh.dim_country c ON c.country_id = r.country_id
JOIN dwh.dim_product p ON p.product_id  = r.product_id
WHERE r.net_sales > 0
  AND r.rn <= 10
ORDER BY c.country_name, r.rn;
"""

# 2. Get data from database
df = run_query(query)

# 3. Show data preview
print("\nData preview:")
print(df.head(10))

# 4. Check if we have data
if df.empty:
    print("\nno data returned from database.")
else:
    # 5. Visualization – Top 10 products per country
    plt.figure(figsize=(12, 7))
    top_countries = df["country_name"].value_counts().nlargest(5).index
    subset = df[df["country_name"].isin(top_countries)]

    sns.barplot(
        data=subset,
        x="net_sales",
        y="product",
        hue="country_name",
        dodge=False
    )

    plt.title("Top 10 Products per Country (Ranked by Net Sales)")
    plt.xlabel("Net Sales (USD)")
    plt.ylabel("Product")
    plt.legend(title="Country", bbox_to_anchor=(1.05, 1), loc="upper left")
    plt.tight_layout()
    plt.show()

    # 6. Short summary in terminal
    top_country = df.groupby("country_name")["net_sales"].sum().idxmax()
    top_country_value = df.groupby("country_name")["net_sales"].sum().max()
    print(f"\nLand med høyest samlet produktomsetning: {top_country} (${top_country_value:,.2f})")
    print("Grafen viser tydelig topp-produktene per land, rangert ved hjelp av ROW_NUMBER().")