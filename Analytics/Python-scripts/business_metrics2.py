"""
BUSINESS METRICS ANALYSIS – RETURN RATE PER MONTH

This analysis calculates the monthly return rate as an indicator of
customer satisfaction and product performance.

Formula:
return_rate = |returns| / (sales + |returns|)

The SQL query sums monthly sales and return values in two subsets,
joins them (FULL OUTER JOIN) to cover all months, and then calculates
the return rate as a percentage.

This is a KPI analysis that can be used to monitor trends in
customer satisfaction and product quality over time – an important aspect of business analytics.
"""

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from utils import run_query
import matplotlib
matplotlib.use("TkAgg")

# 1. SQL-query (inline)
query = """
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
      COALESCE(r.returns_amount,0)
      / (COALESCE(s.sales_amount,0) + COALESCE(r.returns_amount,0))
    , 4)
  END AS return_rate_pct
FROM sales_m s
FULL OUTER JOIN returns_m r
  ON r.year = s.year AND r.month = s.month
ORDER BY year, month;
"""

# 2. Get data from database
df = run_query(query)

# 3. Show data preview
print("\nData preview:")
print(df.head(10))

# 4. Check if we have data
if df.empty:
    print("\n⚠️ Ingen data returnert fra databasen.")
else:
    # 5.  ata preparation
    df["year"] = df["year"].astype(int)
    df["month"] = df["month"].astype(int)
    df["return_rate_pct"] = df["return_rate_pct"] * 100  # konverter til prosent

    # 6. Visualizaation 1 – Monthly return rate per year
    plt.figure(figsize=(10, 5))
    sns.lineplot(
        data=df,
        x="month",
        y="return_rate_pct",
        hue="year",
        marker="o"
    )
    plt.title("Monthly Return Rate (%) by Year")
    plt.xlabel("Month")
    plt.ylabel("Return Rate (%)")
    plt.tight_layout()
    plt.show()

    # 7. Visualization 2 – Monthly sales vs returns (amount)
    plt.figure(figsize=(10, 6))
    df_melt = df.melt(
        id_vars=["year", "month"],
        value_vars=["sales_amount", "returns_amount"],
        var_name="type",
        value_name="amount"
    )
    sns.lineplot(
        data=df_melt,
        x="month",
        y="amount",
        hue="type",
        style="year",
        markers=True,
        dashes=False
    )
    plt.title("Monthly Sales vs Returns (Amount)")
    plt.xlabel("Month")
    plt.ylabel("Amount (USD)")
    plt.tight_layout()
    plt.show()

    # 8. Summary in terminal
    avg_rate = df["return_rate_pct"].mean()
    last_rate = df["return_rate_pct"].iloc[-1]
    print(f"\nGjennomsnittlig retur-rate: {avg_rate:.2f}%")
    print(f"Siste målte retur-rate: {last_rate:.2f}%")
    print("Analysen viser utviklingen i retur-rate over tid, som en indikator på produktytelse og kundetilfredshet.")