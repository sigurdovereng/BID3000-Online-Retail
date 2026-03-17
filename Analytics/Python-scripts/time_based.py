"""
TIME-BASED ANALYSIS

This analysis shows the monthly net revenue (sales minus returns)
and year-over-year (YoY) growth per month.

The SQL query retrieves data directly from the data warehouse (dwh.fact_sales and dwh.fact_returns),
aggregates net revenue, and calculates the percentage change compared to the same month in the previous year.
"""

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from utils import run_query


# 1. SQL-spørring (inline)
query = """
WITH monthly AS (
  SELECT dd.year, dd.month,
         SUM(fs.total_amount) AS sales_amount,
         0::numeric AS returns_amount
  FROM dwh.fact_sales fs
  JOIN dwh.dim_date dd ON dd.date_id = fs.date_id
  GROUP BY dd.year, dd.month
  UNION ALL
  SELECT dd.year, dd.month,
         0::numeric,
         SUM(fr.return_total_amount)
  FROM dwh.fact_returns fr
  JOIN dwh.dim_date dd ON dd.date_id = fr.date_id
  GROUP BY dd.year, dd.month
),
net AS (
  SELECT year, month,
         SUM(sales_amount) - SUM(returns_amount) AS net_sales
  FROM monthly
  GROUP BY year, month
)
SELECT year,
       month,
       net_sales,
       LAG(net_sales) OVER (ORDER BY year, month) AS prev_month,
       LAG(net_sales, 12) OVER (ORDER BY year, month) AS prev_year_same_month,
       CASE
         WHEN LAG(net_sales, 12) OVER (ORDER BY year, month) IS NULL THEN NULL
         ELSE ROUND(
           (net_sales - LAG(net_sales, 12) OVER (ORDER BY year, month))
           / NULLIF(LAG(net_sales, 12) OVER (ORDER BY year, month), 0),
           4
         )
       END AS yoy_growth_pct
FROM net
ORDER BY year, month;
"""


# 2. Get 
df = run_query(query)

# 3. show data preview
print("\nData preview:")
print(df.head())

# 4. convert columns to appropriate types
df["month"] = df["month"].astype(int)
df["year"] = df["year"].astype(int)

# 5. Visualizationn 1: monthly net sales per year
plt.figure(figsize=(10, 5))
sns.lineplot(data=df, x="month", y="net_sales", hue="year", marker="o")
plt.title("Monthly Net Sales per Year")
plt.xlabel("Month")
plt.ylabel("Net Sales (USD)")
plt.tight_layout()
plt.show()

# 6. Visualization 2: Year-over-Year Growth
plt.figure(figsize=(10, 5))
sns.lineplot(data=df, x="month", y="yoy_growth_pct", hue="year", marker="o", palette="rocket")
plt.title("Year-over-Year Growth by Month")
plt.xlabel("Month")
plt.ylabel("YoY Growth (%)")
plt.tight_layout()
plt.show()

# 7. Short summary in terminal
avg_growth = df["yoy_growth_pct"].mean(skipna=True)
latest = df.dropna(subset=["yoy_growth_pct"]).iloc[-1]["yoy_growth_pct"]

print(f"\nGjennomsnittlig månedlig YoY-vekst: {avg_growth:.2%}")
print(f"Siste målte YoY-vekst: {latest:.2%}")
