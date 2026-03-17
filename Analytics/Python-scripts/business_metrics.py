"""
BUSINESS METRICS ANALYSIS – CUSTOMER LIFETIME VALUE

This analysis calculates customer “Lifetime Value” (LTV) based on
net revenue (sales − returns) and activity level over time.

Formula:
LTV = SUM(sales − returns) per customer
	•	number of distinct months the customer has been active
	•	average value per positive transaction

The SQL query retrieves all sales and returns, combines them into a single
data source (net_fact), adds a time dimension, and then aggregates
key metrics per customer. The result provides insight into which customers
contribute the most to total revenue over time.

This is an example of a KPI calculation specific to the “customer analytics” domain.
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
LIMIT 100;
"""

# 2. Get data from database
df = run_query(query)

# 3. Check data preview
print("\nData preview:")
print(df.head(10))

# 4. Check if we have data
if df.empty:
    print("\n⚠️ Ingen data returnert fra databasen.")
else:
    # 5. Visualization 1 – Distribution of LTV
    plt.figure(figsize=(10, 6))
    sns.histplot(df["lifetime_value"], bins=20, kde=True)
    plt.title("Distribution of Customer Lifetime Value (Top 100 Customers)")
    plt.xlabel("Lifetime Value (USD)")
    plt.ylabel("Number of Customers")
    plt.tight_layout()
    plt.show()

    # 6. Visualization 2 – LTV vs Active Months
    plt.figure(figsize=(10, 6))
    sns.scatterplot(
        data=df,
        x="active_months",
        y="lifetime_value",
        size="avg_positive_line_value",
        sizes=(30, 200),
        alpha=0.7
    )
    plt.title("Customer Lifetime Value vs Active Months")
    plt.xlabel("Active Months")
    plt.ylabel("Lifetime Value (USD)")
    plt.tight_layout()
    plt.show()

    # 7. Summary in terminal
    top_customer = df.iloc[0]["customer_id"]
    top_ltv = df.iloc[0]["lifetime_value"]
    avg_ltv = df["lifetime_value"].mean()
    print(f"\nAntall kunder analysert: {len(df)}")
    print(f"Høyeste Lifetime Value: ${top_ltv:,.2f} (kunde {top_customer})")
    print(f"Gjennomsnittlig LTV (topp 100): ${avg_ltv:,.2f}")
    print("Analysen kombinerer aggregering og KPI-beregning for å identifisere de mest verdifulle kundene.")