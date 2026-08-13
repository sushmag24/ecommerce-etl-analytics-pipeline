# End-to-End E-Commerce Sales Analytics & ETL Pipeline

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![SQL Server](https://img.shields.io/badge/SQL%20Server-2019+-CC292B?style=for-the-badge&logo=microsoft-sql-server&logoColor=white)](https://www.microsoft.com/sql-server)
[![Power BI](https://img.shields.io/badge/Power%20BI-Analytics-F2C811?style=for-the-badge&logo=power-bi&logoColor=black)](https://powerbi.microsoft.com/)
[![Pandas](https://img.shields.io/badge/Pandas-ETL-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Pytest](https://img.shields.io/badge/Pytest-Testing-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)](https://docs.pytest.org/)

---

## Project Overview

When working with raw e-commerce transaction data, datasets often arrive with formatting issues, duplicate rows, and missing values. Common raw data issues in this dataset include:
- **Inconsistent date formats** (`YYYY-MM-DD`, `DD/MM/YYYY`, mixed strings)
- **Missing essential keys** (`OrderID`, `CustomerID`, `OrderDate`)
- **Duplicate order entries** (which artificially inflate revenue metrics)
- **Invalid customer data** (negative ages, missing or non-standard gender values)
- **Out-of-range financial and numeric values** (negative shipping fees, zero/negative order quantities, ratings outside 1–5)

If raw data is not cleaned before analysis, business dashboards can show inaccurate revenue numbers, wrong order counts, and flawed customer insights.

This project implements a complete, fresher-friendly **E-Commerce ETL & Analytics Pipeline**. It ingests raw data from SQL Server (or a local CSV fallback), cleans and validates records using Python and Pandas, logs rejected rows to an audit file, saves clean data into SQLite and Excel, and powers downstream **SQL analytical queries** and a **Power BI dashboard**.

---

## Project Architecture

```text
  +-----------------------+
  |  Raw Data Ingestion   |
  |  (SQL Server / CSV)   |
  +-----------+-----------+
              |
              v
  +-----------------------+
  |  Python ETL Pipeline  |
  | (clean_sales_data)    |
  |  - Standardize Dates  |
  |  - Deduplicate Orders |
  |  - Validate Ranges    |
  +-----------+-----------+
              |
      +-------+-------+-----------------------+
      |               |                       |
      v               v                       v
+-----------+   +-----------+           +-----------+
| Cleaned   |   | Rejected  |           | SQL Table |
| Excel/CSV |   | Audit CSV |           | Database  |
| Output    |   | Output    |           | Export    |
+-----+-----+   +-----------+           +-----+-----+
      |                                       |
      +-------------------+-------------------+
                          |
                          v
            +---------------------------+
            |    SQL Analytics Suite    |
            |  & Power BI Dashboards    |
            +---------------------------+
```

---

## Key Features

- **Flexible Ingestion**: Automatically detects installed SQL Server ODBC drivers (`ODBC Driver 17`, `ODBC Driver 18`, `SQL Server`) and falls back to local CSV if SQL Server is not connected.
- **Automated Data Cleaning**:
  - Converts mixed date strings into clean ISO timestamps (`OrderDate`, `Delivery Date`).
  - Removes duplicate entries based on `OrderID`.
  - Replaces out-of-range customer ages (`< 1` or `> 100`) and unmapped gender entries with `NA`.
  - Ensures non-negative shipping costs (`>= 0`) and sets minimum order quantity to `1`.
  - Keeps rating scores within the valid range of 1.0 to 5.0.
- **Audit & Rejected Row Tracking**: Writes uncleaned or dropped rows to `output/rejected_rows.csv` and records row counts in `data_summary.csv`.
- **SQL Analytics Suite**: 9 analytical SQL files + 1 master query script covering aggregations, `GROUP BY`, `CASE` logic, CTEs, and window functions (`DENSE_RANK`, `RANK`, `LAG`, `NTILE`).
- **Star Schema Data Modeling**: Clearly defined dimensional model (`FactSales`, `DimCustomer`, `DimProduct`, `DimDate`, `DimLocation`, `DimFulfillment`).
- **Power BI Reporting**: Integrates with `Ecommerce Sales Report.pbix` using 16 standard DAX measures.
- **Automated Unit Testing**: Includes `pytest` test cases to verify data transformations and edge cases.

---

## Tech Stack

- **Data Processing & ETL**: Python 3.9+, Pandas, OpenPyXL, PyYAML, PyODBC
- **Database Engine**: Microsoft SQL Server / SQLite (Local Validation)
- **Data Analytics & SQL**: ANSI SQL / T-SQL (Window Functions, CTEs, Aggregations)
- **Business Intelligence**: Microsoft Power BI Desktop (`.pbix`)
- **Testing**: Pytest

---

## Dataset Overview & Schema

| Column Name | Raw Input Type | Validation & Transformation Rule | Cleaned Database Type |
| :--- | :--- | :--- | :--- |
| `OrderID` | Numeric / Text | Required Primary Key, Deduplicated | `BIGINT` |
| `OrderDate` | String | Mixed date strings parsed to timestamp | `DATETIME2` |
| `Delivery Date` | String | Mixed date strings parsed to timestamp | `DATETIME2` |
| `CustomerID` | Numeric / Text | Required Customer Key | `BIGINT` |
| `Customer Age` | Numeric / Text | Valid range [1, 100]; invalid set to NA | `FLOAT` |
| `Customer Gender`| String | Uppercased; non-M/F set to NA | `NVARCHAR` |
| `Location` | String | Trimmed & Title-cased | `NVARCHAR` |
| `Zone` | String | Trimmed & Title-cased | `NVARCHAR` |
| `Delivery Type` | String | Trimmed & Title-cased | `NVARCHAR` |
| `Product Category`| String | Trimmed text | `NVARCHAR` |
| `SubCategory` | String | Trimmed text | `NVARCHAR` |
| `Product` | String | Trimmed product name | `NVARCHAR` |
| `Unit Price` | Numeric | Numeric conversion | `FLOAT` |
| `Shipping Fee` | Numeric | Numeric conversion, minimum capped at `0` | `FLOAT` |
| `Order Quantity` | Numeric | Minimum value set to `1` | `FLOAT` |
| `Sale Price` | Numeric | Non-null sale price | `FLOAT` |
| `Status` | String | Title-cased (Delivered, Returned, Pending) | `NVARCHAR` |
| `Reason` | String | Empty string if NA | `NVARCHAR` |
| `Rating` | Numeric | Capped between [1, 5] | `FLOAT` |

---

## SQL Analytics Queries (`sql/`)

The repository includes 10 SQL analytics queries located in the `sql/` folder:

| Query File | SQL Concepts Used | Business Purpose |
| :--- | :--- | :--- |
| [01_kpi_overview.sql](sql/01_kpi_overview.sql) | Aggregations (`SUM`, `COUNT`, `AVG`, `DISTINCT`) | Summarizes Total Sales, Total Orders, AOV, Total Units, and Average Rating |
| [02_sales_by_category.sql](sql/02_sales_by_category.sql) | `GROUP BY`, Revenue Share % | Identifies sales distribution across categories and subcategories |
| [03_top_products.sql](sql/03_top_products.sql) | CTE, `DENSE_RANK()` Window Function | Ranks top 10 products by total revenue |
| [04_top_customers.sql](sql/04_top_customers.sql) | CTE, `RANK()`, `CASE` Statements | Segments high-value VIP, Gold, and Silver customers |
| [05_sales_by_region.sql](sql/05_sales_by_region.sql) | `GROUP BY`, Regional Breakdown | Shows sales volume and revenue by location and zone |
| [06_monthly_sales_trend.sql](sql/06_monthly_sales_trend.sql) | Date Functions / Aggregations | Tracks monthly revenue trends and sales volume |
| [07_mom_sales_growth.sql](sql/07_mom_sales_growth.sql) | CTE, `LAG()` Window Function | Calculates Month-over-Month (MoM) sales difference and % growth |
| [08_delivery_and_returns.sql](sql/08_delivery_and_returns.sql) | `CASE`, Conditional Aggregations | Analyzes return counts, return reasons, and lost revenue |
| [09_customer_demographics.sql](sql/09_customer_demographics.sql) | CTE, `CASE` Age Grouping | Breaks down customer spend across age brackets and gender |
| [master_analytics.sql](sql/master_analytics.sql) | Master SQL Script | Combines all analytical queries into a single execution script |

---

## Power BI Dashboard & DAX Measures (`docs/dax-measures.md`)

The file `Ecommerce Sales Report.pbix` contains an interactive dashboard with visuals for core sales metrics, category performance, regional sales, and order return analysis.

### Main DAX Measures Used:
- **Total Sales**: `SUM(Table1[Sale Price])`
- **Total Orders**: `DISTINCTCOUNT(Table1[OrderID])`
- **Total Customers**: `DISTINCTCOUNT(Table1[CustomerID])`
- **Average Order Value (AOV)**: `DIVIDE([Total Sales], [Total Orders], 0)`
- **Return Rate %**: `DIVIDE([Returned Orders], [Total Orders], 0) * 100`
- **Sales MoM Growth %**: Calculates month-over-month sales growth using `PREVIOUSMONTH` and `DIVIDE`.

---

## Project Structure

```text
End-to-End-E-Commerce-ETL-Analytics-Pipeline/
├── config.yaml                       # Database & file path configuration
├── pipeline.py                       # Main Python ETL pipeline script
├── requirements.txt                  # Python package dependencies
├── Ecommerce Sales Report.pbix       # Power BI report file
├── Ecommerce Sales Dataset(raw data).csv # Raw input CSV dataset
├── sql/                              # SQL analytics queries
│   ├── 01_kpi_overview.sql
│   ├── 02_sales_by_category.sql
│   ├── 03_top_products.sql
│   ├── 04_top_customers.sql
│   ├── 05_sales_by_region.sql
│   ├── 06_monthly_sales_trend.sql
│   ├── 07_mom_sales_growth.sql
│   ├── 08_delivery_and_returns.sql
│   ├── 09_customer_demographics.sql
│   └── master_analytics.sql
├── docs/                             # Documentation files
│   ├── data-model.md                 # Star Schema & ER Diagram
│   ├── dax-measures.md               # DAX measure definitions
│   ├── business-questions.md         # 10 Business analytics questions & queries
│   └── data-quality.md               # Data cleaning rules & audit details
├── scripts/                          # Script utilities
│   └── validate_sql_analytics.py     # SQL query validator script
├── tests/                            # Pytest unit tests
│   └── test_pipeline.py              # Cleaning and validation test suite
└── output/                           # Generated pipeline outputs
    ├── cleaned_sales_data.xlsx       # Cleaned dataset Excel file
    ├── data_quality_report.txt       # Data audit text summary
    ├── data_summary.csv              # Count of accepted vs rejected rows
    ├── rejected_rows.csv             # Isolated invalid records
    ├── ecommerce.db                  # Cleaned SQLite database
    └── pipeline_log.txt              # Pipeline execution log
```

---

## Getting Started

### 1. Prerequisites
- Python 3.9+
- Optional: Microsoft SQL Server & ODBC Driver 17 or 18 (if connecting to SQL Server)

### 2. Setup Environment
Clone the project and install requirements:
```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment (Windows)
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Run the ETL Pipeline
Run the main script to process and clean raw data:
```bash
python pipeline.py
```

### 4. Run Unit Tests
Verify data cleaning functions with pytest:
```bash
python -m pytest tests/test_pipeline.py
```

### 5. Validate SQL Queries
Test all SQL analytical queries against the processed database:
```bash
python scripts/validate_sql_analytics.py
```

---

## SQL Server Setup (Optional)

To load raw data into a live SQL Server instance, use the following schema setup in SSMS:

```sql
CREATE DATABASE Ecommerce;
GO
USE Ecommerce;
GO

CREATE TABLE dbo.Ecommerce_Raw_Data (
    OrderDate NVARCHAR(100) NULL,
    [Delivery Date] NVARCHAR(100) NULL,
    OrderID NVARCHAR(100) NULL,
    CustomerID NVARCHAR(100) NULL,
    [Customer Age] NVARCHAR(100) NULL,
    [Customer Gender] NVARCHAR(100) NULL,
    Location NVARCHAR(255) NULL,
    Zone NVARCHAR(255) NULL,
    [Delivery Type] NVARCHAR(255) NULL,
    [Product Category] NVARCHAR(255) NULL,
    SubCategory NVARCHAR(255) NULL,
    Product NVARCHAR(255) NULL,
    [Unit Price] NVARCHAR(100) NULL,
    [Shipping Fee] NVARCHAR(100) NULL,
    [Order Quantity] NVARCHAR(100) NULL,
    [Sale Price] NVARCHAR(100) NULL,
    Status NVARCHAR(255) NULL,
    Reason NVARCHAR(255) NULL,
    Rating NVARCHAR(100) NULL
);
GO
```

---

## Practical Challenges & Solutions

1. **Mixed Date Formats in Source Data**:
   - *Challenge*: Order dates arrived in mixed string formats (`YYYY-MM-DD`, `DD/MM/YYYY`), causing conversion issues.
   - *Solution*: Used Pandas `pd.to_datetime(..., format='mixed', errors='coerce')` to safely parse dates into standardized datetime values.

2. **Different ODBC Driver Versions**:
   - *Challenge*: Environments vary between `ODBC Driver 17`, `ODBC Driver 18`, and default `SQL Server` drivers.
   - *Solution*: Built fallback logic in `pipeline.py` that loops through installed drivers and falls back to a local CSV file if SQL Server is unreachable.

3. **Tracking Rejected Data**:
   - *Challenge*: Dropping invalid records quietly makes auditing difficult.
   - *Solution*: Saved all rejected records to `output/rejected_rows.csv` along with count summaries in `data_summary.csv` so invalid rows can be reviewed.

## Summary & Purpose

This project was built for portfolio demonstration to show practical skills in Data Engineering (ETL), SQL Analytics, and Power BI dashboarding.

