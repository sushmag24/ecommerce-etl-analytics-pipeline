# End-to-End E-Commerce Sales Analytics & ETL Pipeline

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![SQL Server](https://img.shields.io/badge/SQL%20Server-2019+-CC292B?style=for-the-badge&logo=microsoft-sql-server&logoColor=white)](https://www.microsoft.com/sql-server)
[![Power BI](https://img.shields.io/badge/Power%20BI-Analytics-F2C811?style=for-the-badge&logo=power-bi&logoColor=black)](https://powerbi.microsoft.com/)
[![Pandas](https://img.shields.io/badge/Pandas-ETL-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Pytest](https://img.shields.io/badge/Pytest-Testing-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)](https://docs.pytest.org/)

---

## Executive Summary & Business Problem

In modern e-commerce operations, transaction data streams in from multiple channels with varying quality standards. Raw datasets are frequently corrupted by:
- **Inconsistent date formats** (`YYYY-MM-DD`, `DD/MM/YYYY`, mixed string types)
- **Missing or null critical keys** (`OrderID`, `CustomerID`, `OrderDate`)
- **Duplicate transaction entries** causing artificial revenue inflation
- **Demographic anomalies** (negative customer ages, unspecified genders)
- **Unbounded financial values** (negative shipping fees, zero quantities, out-of-range customer ratings)

Without automated data quality pipelines, decision-makers face inaccurate financial KPIs, flawed inventory forecasts, and misleading customer analytics.

This project delivers a **production-style, fresher-friendly E-Commerce Sales Analytics & ETL solution** that ingests raw sales data from SQL Server, applies automated Pandas data cleaning & validation rules, rejects corrupted records into audit files, exports cleaned analytical tables, and powers downstream **SQL Analytics** and **Power BI Dashboards**.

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
  |  - Normalize Dates    |
  |  - Deduplicate Orders |
  |  - Validate Boundaries|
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
            |  Advanced SQL Analytics   |
            |  & Power BI Dashboards    |
            +---------------------------+
```

---

## Key Features & Capabilities

- **Robust Ingestion & Resilient Fallback**: Dynamic ODBC connection retry logic (`ODBC Driver 17 for SQL Server`, `ODBC Driver 18 for SQL Server`, `SQL Server`) with automated fallback to local raw dataset.
- **Automated Data Cleaning & Validation**: 
  - Standardizes mixed date formats to ISO datetime objects.
  - Enforces strict deduplication on `OrderID`.
  - Replaces invalid ages (`< 1` or `> 100`) and invalid genders with `NA`.
  - Clips shipping fees (`>= 0`) and enforces minimum order quantities (`>= 1`).
  - Constrains rating scores strictly between 1.0 and 5.0.
- **Auditability & Rejected Record Isolation**: Separates invalid rows into `output/rejected_rows.csv` and outputs summary statistics in `data_summary.csv`.
- **Advanced SQL Analytics Suite**: 9 standalone SQL scripts + 1 master query file incorporating `JOIN`, `GROUP BY`, `CASE`, `CTE`, and `Window Functions` (`DENSE_RANK`, `RANK`, `LAG`, `NTILE`).
- **Star Schema Dimensional Data Model**: Fully documented dimensional architecture (`FactSales`, `DimCustomer`, `DimProduct`, `DimDate`, `DimLocation`, `DimFulfillment`).
- **Production Power BI & DAX Reference**: 16 custom DAX measures compatible with the included `Ecommerce Sales Report.pbix` dashboard.
- **Automated Testing Suite**: Full `pytest` integration validating cleaning functions and boundary edge cases.

---

## Technical Tech Stack

- **Data Processing & ETL**: Python 3.9+, Pandas, OpenPyXL, PyYAML, PyODBC
- **Database Engine**: Microsoft SQL Server / SQLite (Local Validation Engine)
- **Data Analytics & SQL**: ANSI SQL / T-SQL (Window Functions, CTEs, Aggregations)
- **Business Intelligence**: Microsoft Power BI Desktop (`.pbix`)
- **Testing & Quality Assurance**: Pytest framework

---

## Dataset Overview & Schema

| Column Name | Ingest Type | Validation & Transformation Rule | Cleaned Type |
| :--- | :--- | :--- | :--- |
| `OrderID` | Numeric / Text | Required Primary Key, Deduplicated | `BIGINT` |
| `OrderDate` | String | Format mixed parsed to timestamp | `DATETIME2` |
| `Delivery Date` | String | Format mixed parsed to timestamp | `DATETIME2` |
| `CustomerID` | Numeric / Text | Required Customer Key | `BIGINT` |
| `Customer Age` | Numeric / Text | Bounded [1, 100]; invalid set to NA | `FLOAT` |
| `Customer Gender`| String | Uppercased; non-M/F set to NA | `NVARCHAR` |
| `Location` | String | Trimmed & Title-cased | `NVARCHAR` |
| `Zone` | String | Trimmed & Title-cased | `NVARCHAR` |
| `Delivery Type` | String | Trimmed & Title-cased | `NVARCHAR` |
| `Product Category`| String | Trimmed text | `NVARCHAR` |
| `SubCategory` | String | Trimmed text | `NVARCHAR` |
| `Product` | String | Trimmed product title | `NVARCHAR` |
| `Unit Price` | Numeric | Numeric conversion | `FLOAT` |
| `Shipping Fee` | Numeric | Numeric conversion, non-negative clip (`>= 0`) | `FLOAT` |
| `Order Quantity` | Numeric | Bounded to minimum `1` | `FLOAT` |
| `Sale Price` | Numeric | Non-null sale price | `FLOAT` |
| `Status` | String | Title-cased (Delivered, Returned, Pending) | `NVARCHAR` |
| `Reason` | String | Default empty string if NA | `NVARCHAR` |
| `Rating` | Numeric | Constrained between [1, 5] | `FLOAT` |

---

## SQL Analytics Query Suite (`sql/`)

The project includes 10 SQL analytics queries located in the `sql/` directory:

| Query File | Key SQL Techniques | Business Value |
| :--- | :--- | :--- |
| [01_kpi_overview.sql](sql/01_kpi_overview.sql) | Aggregations (`SUM`, `COUNT`, `AVG`, `DISTINCT`) | Computes Total Sales, Total Orders, AOV, Total Units, and Rating |
| [02_sales_by_category.sql](sql/02_sales_by_category.sql) | `GROUP BY`, Revenue Percentage Calculation | Identifies top revenue categories and subcategories |
| [03_top_products.sql](sql/03_top_products.sql) | CTE, `DENSE_RANK()` Window Function | Ranks top 10 products by revenue and volume |
| [04_top_customers.sql](sql/04_top_customers.sql) | CTE, `RANK()`, `CASE` Customer Tiers | Ranks VIP, Gold, Silver, Bronze customer segments |
| [05_sales_by_region.sql](sql/05_sales_by_region.sql) | `GROUP BY`, Zone Contribution % | Analyzes sales distribution by location and zone |
| [06_monthly_sales_trend.sql](sql/06_monthly_sales_trend.sql) | Date Substring / Aggregations | Evaluates monthly sales velocity and seasonality |
| [07_mom_sales_growth.sql](sql/07_mom_sales_growth.sql) | CTE, `LAG()` Window Function | Calculates Month-over-Month (MoM) sales growth & % change |
| [08_delivery_and_returns.sql](sql/08_delivery_and_returns.sql) | `CASE`, Conditional Aggregation | Analyzes return rates, lost revenue, and return reasons |
| [09_customer_demographics.sql](sql/09_customer_demographics.sql) | CTE, `CASE` Age Binning | Evaluates spending across age groups and gender |
| [master_analytics.sql](sql/master_analytics.sql) | Comprehensive Master Script | All queries combined into a single executable script |

---

## Power BI Dashboard & DAX Measures (`docs/dax-measures.md`)

The repository contains `Ecommerce Sales Report.pbix`, providing visual insights across sales KPIs, regional trends, product rankings, and return analytics.

### Key DAX Measures Implemented:
- **Total Sales**: `SUM(Table1[Sale Price])`
- **Total Orders**: `DISTINCTCOUNT(Table1[OrderID])`
- **Total Customers**: `DISTINCTCOUNT(Table1[CustomerID])`
- **Average Order Value (AOV)**: `DIVIDE([Total Sales], [Total Orders], 0)`
- **Return Rate %**: `DIVIDE([Returned Orders], [Total Orders], 0) * 100`
- **Sales MoM Growth %**: Uses `PREVIOUSMONTH` and `DIVIDE` to track MoM revenue variance.

---

## Project Structure

```text
End-to-End-E-Commerce-ETL-Analytics-Pipeline/
├── config.yaml                       # Dynamic database & file path configurations
├── pipeline.py                       # Core Python ETL pipeline script
├── requirements.txt                  # Python dependencies
├── Ecommerce Sales Report.pbix       # Power BI Dashboard file
├── Ecommerce Sales Dataset(raw data).csv # Raw input dataset
├── sql/                              # Production SQL Analytics Query Suite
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
├── docs/                             # Engineering & Analytics Documentation
│   ├── data-model.md                 # Data Model & ER Diagram (Mermaid)
│   ├── dax-measures.md               # Power BI DAX Measure documentation
│   ├── business-questions.md         # 10 Detailed Business Questions & Solutions
│   └── data-quality.md               # Data Quality & Cleaning Logic details
├── scripts/                          # Utility & Validation Scripts
│   └── validate_sql_analytics.py     # Automated SQL query execution validator
├── tests/                            # Pytest Automated Test Suite
│   └── test_pipeline.py              # Cleaning & transformation unit tests
└── output/                           # Pipeline Output Artifacts (Generated)
    ├── cleaned_sales_data.xlsx       # Styled Excel Table output
    ├── data_quality_report.txt       # Data quality audit text report
    ├── data_summary.csv              # Accepted vs rejected counts
    ├── rejected_rows.csv             # Isolated invalid records
    ├── ecommerce.db                  # Local SQLite database export
    └── pipeline_log.txt              # Execution logger file
```

---

## Quick Start & Setup Instructions

### 1. Prerequisites
- Python 3.9+ installed
- SQL Server installed (Optional for local file runs)
- ODBC Driver 17/18 for SQL Server (Optional)

### 2. Environment Setup
Clone the repository and install dependencies:
```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment (Windows)
.venv\Scripts\activate

# Install required dependencies
pip install -r requirements.txt
```

### 3. Run the ETL Pipeline
Execute the main ETL pipeline:
```bash
python pipeline.py
```

### 4. Run Automated Unit Tests
Run the pytest suite to verify cleaning functionality:
```bash
python -m pytest tests/test_pipeline.py
```

### 5. Validate SQL Analytics Queries
Validate all SQL analytical queries against the cleaned database:
```bash
python scripts/validate_sql_analytics.py
```

---

## SQL Server Database Setup (Optional)

If running with a live SQL Server database instance, run the following commands in SSMS:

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

## Challenges and Solutions

1. **Mixed Date Formats in Raw Feed**:
   - *Challenge*: Order dates contained mixed formats (`YYYY-MM-DD`, `DD/MM/YYYY`) causing database ingestion failures.
   - *Solution*: Leveraged Pandas `to_datetime(format='mixed', errors='coerce')` to standardize all timestamps into unified datetime objects.

2. **Divergent SQL ODBC Drivers**:
   - *Challenge*: Different Windows machines have distinct SQL Server ODBC drivers installed (`ODBC Driver 17`, `ODBC Driver 18`, legacy `SQL Server`).
   - *Solution*: Developed dynamic driver detection in `pipeline.py` that iterates through installed drivers with automatic connection parameters.

3. **Data Loss Prevention & Auditability**:
   - *Challenge*: Silently dropping bad rows creates opaque discrepancies for business auditors.
   - *Solution*: Created a rejected row tracking engine that compares pre- and post-cleaning DataFrame sets, saving rejected records to `output/rejected_rows.csv` with a summary audit file.

---

## License & Author

This project is created for portfolio demonstration purposes to showcase modern, production-grade **Data Engineering (ETL), SQL Analytics, and Business Intelligence** standards.
