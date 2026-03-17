# Online Retail II Data Warehouse

A BID3000 Business Intelligence & Data Warehousing exam project based on the **Online Retail II** dataset.

This project transforms raw retail transaction data into a structured **data warehouse** for reporting, analytics, and visualization. The solution includes a complete **ETL pipeline** in **Pentaho Data Integration**, a **PostgreSQL** data warehouse built with a **star schema**, and analytical outputs in **SQL, Python, and Power BI**.

## Project Goals

The project was designed to answer key business questions such as:

- Which countries generate the highest revenue?
- Which customers buy the most and most frequently?
- Which products perform best in different regions?
- How do sales vary throughout the year?
- What proportion of purchases are returned?

## Tech Stack

- Pentaho Data Integration (PDI / Spoon)
- PostgreSQL
- pgAdmin
- Power BI
- Python
- SQL

## Architecture

The solution follows a classic BI pipeline:

**CSV source data → ETL in Pentaho → PostgreSQL data warehouse → analysis and dashboards**

The warehouse is implemented in the `dwh` schema and uses a **star schema** structure.

## Data Warehouse Design

### Dimension Tables
- `dim_date`
- `dim_country`
- `dim_customer`
- `dim_product`
- `dim_invoice`

### Fact Tables
- `fact_sales`
- `fact_returns`

### Grain
The fact tables are modeled at the **line-item level**:

- `fact_sales`: one row per sold product line
- `fact_returns`: one row per returned product line

This allows detailed analysis across product, customer, country, date, and transaction dimensions.

## ETL Highlights

The ETL pipeline was built in Pentaho and includes:

- extraction from the Online Retail II CSV dataset
- data cleaning and standardization
- duplicate removal
- null and blank value filtering
- surrogate key usage in dimension tables
- loading dimensions before fact tables
- routing negative quantities to returns
- validation of foreign key references

### Data Quality Measures

- Null or blank stock codes are filtered out
- Whitespace is trimmed from text fields
- Unknown `-1` records are used for referential integrity
- Duplicates are removed
- Fact table relationships are validated

## Analytics and Dashboarding

The warehouse was used for analysis and visualization in:

- SQL
- Python
- Power BI

Key analysis areas include:

- top-performing countries by revenue
- customer loyalty
- product performance by country
- monthly revenue trends
- return rate by month

The Power BI dashboard was built to present KPI-focused insights and interactive filtering for easier business analysis.

## Repository Structure

```text
Analytics/
Dashboard/
Database/
Documentation/
ETL/
Report/
Supporting Documentation/
```

## How to Run

1. Create a PostgreSQL database
2. Run `create_dwh.sql` to create the schema and tables
3. Open Pentaho Spoon
4. Configure the PostgreSQL connection and CSV path in the `Full_pipeline` job
5. Execute `Full_pipeline`
6. Verify the loaded data with SQL queries

### Example

```sql
SELECT * FROM dwh.fact_sales;
SELECT * FROM dwh.dim_product;
```
## Future Improvements

Possible future extensions:

- Slowly Changing Dimensions (SCD Type 2)
- Better validation and logging
- More advanced forecasting and customer segmentation

## Team

Developed as part of the BID3000 course in Business Intelligence & Data Warehousing.

- Sharujan Shanmugalingam
- Tobias Hjellum Svensson
- Sigurd Øvereng
- Adrian Stapnes-Forås
- Thor Sanele Haugen
