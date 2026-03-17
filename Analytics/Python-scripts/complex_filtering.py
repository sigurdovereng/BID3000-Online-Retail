"""
COMPLEX FILTERING ANALYSIS

This analysis identifies loyal customers over the past 12 months
based on purchasing activity and absence of returns.

Criteria for “loyal customers”:
	1.	At least 3 distinct active months with purchases within the last 12 months.
	2.	No returns during the same period (filtered using NOT EXISTS).

The query combines several subsets:
	•	‘sales_12’ retrieves all sales from the last 12 months.
	•	‘returns_12’ retrieves customers who have made returns in the same period.
	•	The main query filters out customers from ‘returns_12’ using NOT EXISTS,
and counts active months and purchase lines per customer.

This is an example of complex filtering using subqueries and EXISTS/NOT EXISTS.
"""

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from utils import run_query
import matplotlib
matplotlib.use("TkAgg")

# 1. SQL-query (inline)
query = """
WITH last_date AS (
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
  SELECT fs.customer_key, dd.year, dd.month
  FROM dwh.fact_sales fs
  JOIN dwh.dim_date dd ON dd.date_id = fs.date_id
  WHERE dd.full_date BETWEEN (SELECT start_d FROM period) AND (SELECT end_d FROM period)
),
returns_12 AS (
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
  SELECT 1
  FROM returns_12 r
  WHERE r.customer_key = s.customer_key
)
GROUP BY dc.customer_id
HAVING COUNT(DISTINCT (s.year, s.month)) >= 3
ORDER BY active_months DESC, purchase_lines_in_period DESC, dc.customer_id;
"""

# 2. Get data from database
df = run_query(query)

# 3. Show data preview
print("\nData preview:")
print(df.head(10))

# 4. Check if we have data
if df.empty:
    print("\n⚠️ Ingen lojale kunder funnet i perioden.")
else:
    # 5. Visualization 1:  Distribution of active months
    plt.figure(figsize=(10, 6))
    sns.histplot(data=df, x="active_months", bins=10, kde=True)
    plt.title("Distribution of Active Months Among Loyal Customers")
    plt.xlabel("Active Months in Last 12 Months")
    plt.ylabel("Number of Customers")
    plt.tight_layout()
    plt.show()

    # 6. Visualization 2:  Active months vs purchase lines
    plt.figure(figsize=(10, 6))
    sns.scatterplot(data=df, x="active_months", y="purchase_lines_in_period", alpha=0.7)
    plt.title("Customer Activity: Purchase Lines vs Active Months")
    plt.xlabel("Active Months")
    plt.ylabel("Purchase Lines in Period")
    plt.tight_layout()
    plt.show()

    # 7. Summary in terminal
    avg_months = df["active_months"].mean()
    avg_lines = df["purchase_lines_in_period"].mean()
    print(f"\nAntall lojale kunder funnet: {len(df)}")
    print(f"Gjennomsnittlig aktive måneder: {avg_months:.2f}")
    print(f"Gjennomsnittlig antall kjøpslinjer per kunde: {avg_lines:.2f}")
    print("Filtreringen bruker subqueries og NOT EXISTS for å ekskludere kunder med returer.")