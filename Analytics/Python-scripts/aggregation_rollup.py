"""
AGGREGATION OPERATIONS

This analysis shows net revenue (sales minus returns) aggregated by country,
including a total sum for all countries using the SQL function ROLLUP.

The purpose is to demonstrate multi-level aggregation, where SQL calculates
both partial aggregations (per country) and an overall total within the same query.

The SQL query combines data from dwh.fact_sales and dwh.fact_returns into a single CTE (net_fact),
and then joins the country dimension (dwh.dim_country) to display the result.
"""

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from utils import run_query

# 1. SQL-query (inline)
query = """
WITH net_fact AS (
  SELECT fs.country_id, fs.total_amount AS amt
  FROM dwh.fact_sales fs
  UNION ALL
  SELECT fr.country_id, -fr.return_total_amount AS amt
  FROM dwh.fact_returns fr
)
SELECT
  COALESCE(dc.country_name, 'ALL COUNTRIES') AS country_name,
  ROUND(SUM(nf.amt), 2) AS net_sales
FROM net_fact nf
LEFT JOIN dwh.dim_country dc ON dc.country_id = nf.country_id
GROUP BY ROLLUP (dc.country_name)
ORDER BY
  CASE WHEN dc.country_name IS NULL THEN 1 ELSE 0 END,
  net_sales DESC;
"""

# 2. Get data from database
df = run_query(query)

# 3. Show data preview
print("\nData preview:")
print(df.head(10))

# 4. Split in country and total rows
countries_df = df[df["country_name"] != "ALL COUNTRIES"]
total_row = df[df["country_name"] == "ALL COUNTRIES"]

# 5. check if we have data
if df.empty:
    print("\n⚠️ Ingen data returnert fra databasen.")
else:
    # 6. Visualization – Net sales per country including total
    plt.figure(figsize=(10, 6))
    sns.barplot(data=countries_df, x="net_sales", y="country_name", palette="crest")
    plt.title("Net Sales per Country (including Total via ROLLUP)")
    plt.xlabel("Net Sales (USD)")
    plt.ylabel("Country")

    # Mark total line if exists
    if not total_row.empty:
        total_value = total_row["net_sales"].iloc[0]
        plt.axvline(total_value / len(countries_df), color="red", linestyle="--", label="Average per Country")
        plt.legend()

    plt.tight_layout()
    plt.show()

    # 7. Short summary in terminal
    print(f"\nAntall land: {len(countries_df)}")
    if not total_row.empty:
        print(f"Total netto omsetning (alle land): ${total_row['net_sales'].iloc[0]:,.2f}")
    print("Spørringen demonstrerer multi-level aggregation med ROLLUP ved å vise både landnivå og totalnivå i ett resultat.")