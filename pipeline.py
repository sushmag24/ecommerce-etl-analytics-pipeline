from __future__ import annotations

from pathlib import Path
from typing import Any
import logging
import sys

import pandas as pd
import pyodbc
import yaml
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

import sqlite3

CONFIG_FILE = Path("config.yaml")
_cfg: dict[str, Any] = {}
if CONFIG_FILE.exists():
    try:
        _cfg = yaml.safe_load(CONFIG_FILE.read_text(encoding="utf-8")) or {}
    except Exception:
        _cfg = {}

RAW_FILE = Path(_cfg.get("raw_file", "Ecommerce Sales Dataset(raw data).csv"))
OUTPUT_DIR = Path(_cfg.get("output_dir", "output"))
CLEANED_FILE = OUTPUT_DIR / _cfg.get("cleaned_file", "cleaned_sales_data.xlsx")
REPORT_FILE = OUTPUT_DIR / _cfg.get("report_file", "data_quality_report.txt")
LOG_FILE = OUTPUT_DIR / _cfg.get("log_file", "pipeline_log.txt")
SQL_SERVER = _cfg.get("server", "localhost\\SQLEXPRESS")
SQL_DATABASE = _cfg.get("database", "Ecommerce")
SQL_TABLE = _cfg.get("source_table", "Ecommerce_Raw_Data")
SQL_OUTPUT_TABLE = _cfg.get("output_table", "Table1")


def _get_sql_connection() -> pyodbc.Connection | None:
    available_drivers = pyodbc.drivers()
    preferred_drivers = [
        "ODBC Driver 17 for SQL Server",
        "ODBC Driver 18 for SQL Server",
        "SQL Server",
    ]
    for driver in preferred_drivers:
        if driver in available_drivers:
            try:
                conn_str = (
                    f"DRIVER={{{driver}}};"
                    f"SERVER={SQL_SERVER};"
                    f"DATABASE={SQL_DATABASE};"
                    "Trusted_Connection=yes;"
                )
                if driver == "ODBC Driver 18 for SQL Server":
                    conn_str += "TrustServerCertificate=yes;"
                conn = pyodbc.connect(conn_str, timeout=3)
                return conn
            except Exception:
                continue
    return None


def read_source_data() -> pd.DataFrame:
    conn = _get_sql_connection()
    if conn is not None:
        try:
            return pd.read_sql_query(f"SELECT * FROM [{SQL_TABLE}]", conn)
        finally:
            conn.close()

    logging.warning(
        "SQL Server connection unavailable (%s/%s). Loading raw dataset from file: %s",
        SQL_SERVER,
        SQL_DATABASE,
        RAW_FILE,
    )
    if RAW_FILE.exists():
        if RAW_FILE.suffix.lower() == ".csv":
            return pd.read_csv(RAW_FILE)
        elif RAW_FILE.suffix.lower() in [".xlsx", ".xls"]:
            return pd.read_excel(RAW_FILE)
    raise FileNotFoundError(f"Source raw file not found at: {RAW_FILE.resolve()}")


def write_sql_output(df: pd.DataFrame, table_name: str) -> None:
    # Export to local SQLite DB in output directory for offline SQL analytics validation
    sqlite_db_path = OUTPUT_DIR / "ecommerce.db"
    try:
        with sqlite3.connect(sqlite_db_path) as sq_conn:
            df.to_sql(table_name, sq_conn, if_exists="replace", index=False)
            df.to_sql("Ecommerce_Cleaned_Data", sq_conn, if_exists="replace", index=False)
        logging.info("Saved local SQLite database copy to %s (table: %s)", sqlite_db_path, table_name)
    except Exception as sq_err:
        logging.warning("Failed to write local SQLite database: %s", sq_err)

    conn = _get_sql_connection()
    if conn is None:
        logging.warning("SQL Server unavailable. Cleaned data exported to Excel/CSV and local SQLite DB.")
        return

    cursor = conn.cursor()
    try:
        cursor.execute(f"IF OBJECT_ID(N'dbo.{table_name}', N'U') IS NOT NULL DROP TABLE [dbo].[{table_name}]")
        column_defs = []
        for index, col in enumerate(df.columns):
            safe_name = str(col).replace("]", "]]")
            if not safe_name:
                safe_name = f"Column{index + 1}"
            if pd.api.types.is_integer_dtype(df[col]) or pd.api.types.is_float_dtype(df[col]):
                sql_type = "FLOAT"
            elif pd.api.types.is_datetime64_any_dtype(df[col]):
                sql_type = "DATETIME2"
            else:
                sql_type = "NVARCHAR(MAX)"
            column_defs.append(f"[{safe_name}] {sql_type}")
        cursor.execute(f"CREATE TABLE [dbo].[{table_name}] ({', '.join(column_defs)})")
        conn.commit()

        columns_sql = ", ".join(f"[{str(col).replace(']', ']]')}]" for col in df.columns)
        placeholders = ", ".join(["?"] * len(df.columns))
        insert_sql = f"INSERT INTO [dbo].[{table_name}] ({columns_sql}) VALUES ({placeholders})"
        rows = []
        for row in df.itertuples(index=False, name=None):
            normalized_row = []
            for value in row:
                if pd.isna(value):
                    normalized_row.append(None)
                else:
                    normalized_row.append(value)
            rows.append(tuple(normalized_row))
        cursor.executemany(insert_sql, rows)
        conn.commit()
    finally:
        cursor.close()
        conn.close()


def clean_sales_data(raw_df: pd.DataFrame) -> pd.DataFrame:
    df = raw_df.copy()

    for col in ["OrderDate", "Delivery Date"]:
        if col in df.columns:
            try:
                df[col] = pd.to_datetime(df[col], errors="coerce", format="mixed")
            except TypeError:
                df[col] = pd.to_datetime(df[col], errors="coerce")

    for col in ["OrderID", "CustomerID"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    if "Customer Age" in df.columns:
        df["Customer Age"] = pd.to_numeric(df["Customer Age"], errors="coerce")
        df.loc[df["Customer Age"].notna() & (~df["Customer Age"].between(1, 100)), "Customer Age"] = pd.NA

    if "Customer Gender" in df.columns:
        df["Customer Gender"] = df["Customer Gender"].astype(str).str.strip().str.upper()
        df.loc[~df["Customer Gender"].isin(["M", "F"]), "Customer Gender"] = pd.NA

    if "Location" in df.columns:
        df["Location"] = df["Location"].astype(str).str.strip().str.title()

    if "Zone" in df.columns:
        df["Zone"] = df["Zone"].astype(str).str.strip().str.title()

    if "Delivery Type" in df.columns:
        df["Delivery Type"] = df["Delivery Type"].astype(str).str.strip()
        df["Delivery Type"] = df["Delivery Type"].str.title()

    if "Product Category" in df.columns:
        df["Product Category"] = df["Product Category"].astype(str).str.strip()

    if "SubCategory" in df.columns:
        df["SubCategory"] = df["SubCategory"].astype(str).str.strip()

    if "Product" in df.columns:
        df["Product"] = df["Product"].astype(str).str.strip()

    for col in ["Unit Price", "Shipping Fee", "Order Quantity", "Sale Price"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    for col in ["Shipping Fee", "Order Quantity", "Unit Price", "Sale Price"]:
        if col in df.columns:
            df = df[df[col].notna()]

    if "Shipping Fee" in df.columns:
        df["Shipping Fee"] = pd.to_numeric(df["Shipping Fee"], errors="coerce").clip(lower=0)

    if "Order Quantity" in df.columns:
        df["Order Quantity"] = pd.to_numeric(df["Order Quantity"], errors="coerce")
        df.loc[df["Order Quantity"].le(0), "Order Quantity"] = 1

    if "Status" in df.columns:
        df["Status"] = df["Status"].astype(str).str.strip().str.title()

    if "Reason" in df.columns:
        df["Reason"] = df["Reason"].fillna("")

    if "Rating" in df.columns:
        df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce")
        df = df[df["Rating"].between(1, 5)]

    required_cols = [col for col in ["OrderDate", "OrderID", "CustomerID"] if col in df.columns]
    if "Delivery Date" in df.columns:
        required_cols.append("Delivery Date")
    df = df.dropna(subset=required_cols)
    df = df.drop_duplicates(subset=["OrderID"]).reset_index(drop=True)
    return df


def create_quality_report(df: pd.DataFrame) -> str:
    report_lines = [
        "Data Quality Report",
        "===================",
        f"Rows after cleaning: {len(df)}",
        f"Columns: {', '.join(df.columns)}",
        "",
        "Missing values by column:",
    ]
    missing = df.isna().sum()
    report_lines.extend(f"- {col}: {int(val)}" for col, val in missing.items() if int(val) > 0)
    if not any(int(val) > 0 for val in missing.values):
        report_lines.append("- None")
    report_lines.extend(["", "Summary statistics:"])
    for col in ["Customer Age", "Unit Price", "Shipping Fee", "Order Quantity", "Sale Price", "Rating"]:
        if col in df.columns:
            report_lines.append(f"- {col}: min={df[col].min()}, max={df[col].max()}, mean={df[col].mean():.2f}")
    return "\n".join(report_lines)


def _setup_logging(log_path: Path) -> None:
    logger = logging.getLogger()
    if logger.handlers:
        return
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
    fh = logging.FileHandler(log_path, encoding="utf-8")
    fh.setFormatter(fmt)
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    logger.addHandler(fh)
    logger.addHandler(sh)


def run_pipeline() -> dict[str, Any]:
    OUTPUT_DIR.mkdir(exist_ok=True)
    _setup_logging(LOG_FILE)
    logging.info("Running data pipeline with config: %s", CONFIG_FILE.resolve())

    logging.info("Extracting data from SQL Server: %s/%s [%s]", SQL_SERVER, SQL_DATABASE, SQL_TABLE)
    raw_df = read_source_data()

    logging.info("Starting data cleaning steps...")
    cleaned_df = clean_sales_data(raw_df)

    # Determine rejected rows (rows present in raw but not in cleaned)
    rejected_rows = pd.DataFrame()
    try:
        if "OrderID" in raw_df.columns and "OrderID" in cleaned_df.columns:
            rejected_rows = raw_df[~raw_df["OrderID"].isin(cleaned_df["OrderID"])].copy()
        else:
            common_cols = [c for c in raw_df.columns if c in cleaned_df.columns]
            if common_cols:
                merged = raw_df.merge(
                    cleaned_df[common_cols].drop_duplicates(), how="left", on=common_cols, indicator=True
                )
                rejected_rows = raw_df.loc[merged["_merge"] == "left_only"].copy()
            else:
                rejected_rows = pd.DataFrame()
    except Exception:
        rejected_rows = pd.DataFrame()

    # Save cleaned data (Excel) and CSV summary/rejected outputs
    cleaned_df.to_excel(CLEANED_FILE, index=False, sheet_name="Data")

    # Add Excel table formatting to the sheet
    wb = load_workbook(CLEANED_FILE)
    ws = wb["Data"]
    max_row = len(cleaned_df) + 1
    max_col = len(cleaned_df.columns)
    table_ref = f"A1:{get_column_letter(max_col)}{max_row}"
    table = Table(displayName="Table1", ref=table_ref)
    table.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    ws.add_table(table)
    wb.save(CLEANED_FILE)

    rejected_path = OUTPUT_DIR / "rejected_rows.csv"
    if not rejected_rows.empty:
        rejected_rows.to_csv(rejected_path, index=False)
        logging.warning("Rejected %d rows during validation. See rejected data output.", len(rejected_rows))
        logging.info("Rejected rows saved to %s", rejected_path)
    else:
        logging.info("Rejected rows saved to %s", rejected_path)

    logging.info("Cleaned rows saved to %s", CLEANED_FILE)

    # Write a small summary CSV
    summary_path = OUTPUT_DIR / "data_summary.csv"
    summary = {
        "total_rows": len(raw_df),
        "accepted_rows": len(cleaned_df),
        "rejected_rows": len(rejected_rows),
    }
    pd.DataFrame([summary]).to_csv(summary_path, index=False)
    logging.info("Summary written to %s", summary_path)

    write_sql_output(cleaned_df, SQL_OUTPUT_TABLE)
    logging.info("Data written to SQL Server table: %s", SQL_OUTPUT_TABLE)

    report = create_quality_report(cleaned_df)
    REPORT_FILE.write_text(report, encoding="utf-8")
    logging.info("Pipeline executed successfully. Cleaned data saved to %s.", CLEANED_FILE)

    return {
        "cleaned_rows": len(cleaned_df),
        "cleaned_file": str(CLEANED_FILE),
        "report_file": str(REPORT_FILE),
        "log_file": str(LOG_FILE),
        "rejected_rows_file": str(rejected_path),
        "summary_file": str(summary_path),
    }


if __name__ == "__main__":
    result = run_pipeline()
    print(result)
