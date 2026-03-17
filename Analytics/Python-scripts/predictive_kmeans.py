import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import r2_score
import matplotlib.pyplot as plt
from utils import run_query 

# get sales data from the data warehouse
def get_sales_data():
    query = """
        SELECT 
            dp.product_id,
            dp.description,
            fs.date_id,
            SUM(fs.total_amount) AS total_sales
        FROM dwh.fact_sales fs
        JOIN dwh.dim_product dp ON dp.product_id = fs.product_id
        GROUP BY dp.product_id, dp.description, fs.date_id
        ORDER BY dp.product_id, fs.date_id;
    """
    return run_query(query)

# predictive analysis using linear regression
def predictive_analysis(df):
    if df.empty:
        print("No data available, check your query.")
        return pd.DataFrame()

    results = []

    for pid, group in df.groupby("product_id"):
        if len(group) < 3:
            continue  # need at least 3 data points for regression

        group = group.sort_values("date_id")
        group["time_index"] = range(len(group))
        X = group[["time_index"]]
        y = group["total_sales"]

        model = LinearRegression().fit(X, y)
        trend = model.coef_[0]
        next_pred = model.predict([[len(group)]])[0]
        y_pred = model.predict(X)
        r2 = r2_score(y, y_pred)

        results.append({
            "product_id": pid,
            "description": group["description"].iloc[0],
            "trend": trend,
            "predicted_next_month_sales": round(next_pred, 2),
            "avg_sales": round(y.mean(), 2),
            "r2_score": round(r2, 3)
        })

    if not results:
        print("No products had enough data for analysis.")
        return pd.DataFrame()

    result_df = pd.DataFrame(results)

    # Scaling for growth potential calculation
    scaler = MinMaxScaler()
    result_df[["trend_scaled", "pred_scaled", "r2_scaled"]] = scaler.fit_transform(
        result_df[["trend", "predicted_next_month_sales", "r2_score"]]
    )

    # New growth potential score
    result_df["growth_potential"] = (
        0.5 * result_df["trend_scaled"]
        + 0.3 * result_df["pred_scaled"]
        + 0.2 * result_df["r2_scaled"]
    )

    result_df.sort_values("growth_potential", ascending=False, inplace=True)
    return result_df

# visualization of top products
def visualize_top_products(df, n=5):
    top = df.head(n)

    plt.figure(figsize=(9, 5))
    bars = plt.barh(top["description"], top["growth_potential"],
                    color=plt.cm.Greens(top["r2_score"] / top["r2_score"].max()))

    # Annotate bars with growth potential and R² score
    for bar, val, r2 in zip(bars, top["growth_potential"], top["r2_score"]):
        plt.text(bar.get_width() + 0.02, bar.get_y() + bar.get_height() / 2,
                 f"{val:.2f} (R²={r2:.2f})", va="center", fontsize=9)

    plt.xlabel("Growth Potential Score")
    plt.ylabel("Product")
    plt.title(f"Top {n} Products by Growth Potential (Linear Regression Model)")
    plt.suptitle("Source: dwh.fact_sales · Method: Linear Regression on time-indexed sales",
                 fontsize=8, y=0.94)
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.show()

# main function to run the analysis
def main():
    sales_df = get_sales_data()
    print("Antall rader hentet:", len(sales_df))
    print(sales_df.head(10))

    results = predictive_analysis(sales_df)

    print("\n🏆 Topp 10 produkter med høyest vekstpotensial:\n")
    print(results.head(10)[[
        "description", "trend", "predicted_next_month_sales",
        "r2_score", "growth_potential"
    ]])

    results.to_csv("product_growth_potential.csv", index=False)
    print("\n📊 Resultatet er lagret i 'product_growth_potential.csv'.")

    visualize_top_products(results, n=5)

if __name__ == "__main__":
    main()