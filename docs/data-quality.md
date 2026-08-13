# Data Quality & Cleaning Logic

## Overview
Clean data is essential for accurate analytics. Raw e-commerce transaction data often arrives with missing values, mixed date formats, unformatted text, negative costs, and duplicate orders. The Python ETL pipeline (`pipeline.py`) cleans and validates the dataset before it is exported for SQL analysis and Power BI reporting.

---

## Data Cleaning & Validation Rules Summary

| Data Field / Concept | Raw Data Issue | Ingest & Transformation Rule | Cleaned Result |
| :--- | :--- | :--- | :--- |
| **Mandatory Keys** (`OrderID`, `CustomerID`, `OrderDate`) | Missing/null primary identifiers | `dropna(subset=['OrderID', 'CustomerID', 'OrderDate'])` | Invalid transaction rows dropped and recorded in `rejected_rows.csv` |
| **Duplicates** | Multiple entries for same `OrderID` | `drop_duplicates(subset=['OrderID'])` | Guarantees strict 1:1 order uniqueness |
| **Dates** (`OrderDate`, `Delivery Date`) | Mixed string formats (`YYYY-MM-DD`, `DD-MM-YYYY`) | `pd.to_datetime(df[col], errors='coerce', format='mixed')` | Parsed into standardized ISO `DATETIME2` / timestamp objects |
| **Customer Age** | Negative ages (`-2`), extreme outliers (`> 100`) | Bounded check: `loc[~df['Customer Age'].between(1, 100)] = pd.NA` | Invalid ages replaced with `NA` (preserving order record) |
| **Customer Gender** | Inconsistent casing (`m`, `F`, `x`, spaces) | `str.strip().str.upper()`, set non-M/F to `pd.NA` | Standardized to `'M'` or `'F'` |
| **Locations & Zones** | Leading/trailing whitespace, mixed casing | `str.strip().str.title()` | Clean proper-cased strings (e.g., `'Western'`, `'Zone 1'`) |
| **Shipping Fee** | Negative shipping costs (`-1`) | `pd.to_numeric().clip(lower=0)` | Minimum fee bounded to `0.0` |
| **Order Quantity** | Invalid quantities (`<= 0`) | Set `loc[Order Quantity <= 0] = 1` | Bounded to minimum integer `1` |
| **Rating Score** | Out of bounds ratings (`< 1` or `> 5`) | Filtered `df[df['Rating'].between(1, 5)]` | Rating scores constrained strictly between 1.0 and 5.0 |

---

## Auditability & Rejected Rows Tracking

### 1. Rejected Records Export (`output/rejected_rows.csv`)
During execution, the pipeline automatically compares raw incoming rows with cleaned accepted rows:
```python
rejected_rows = raw_df[~raw_df["OrderID"].isin(cleaned_df["OrderID"])].copy()
rejected_rows.to_csv(OUTPUT_DIR / "rejected_rows.csv", index=False)
```
Any raw row that fails validation is isolated and exported to `output/rejected_rows.csv` for data engineering auditing and root-cause analysis without crashing the pipeline.

### 2. Summary Statistics (`output/data_summary.csv`)
Generates high-level execution counts:
- `total_rows`: Total raw records ingested
- `accepted_rows`: Total clean records passed
- `rejected_rows`: Total failed records rejected

### 3. Data Quality Text Report (`output/data_quality_report.txt`)
Detailed summary text detailing post-cleaning column schema, null count audits per field, min/max/mean metrics for numeric values.

### 4. Automated Execution Logging (`output/pipeline_log.txt`)
Logs pipeline run start, configuration parameters, extraction source, cleaning steps, rejected row warnings, and output write statuses with timestamps.
