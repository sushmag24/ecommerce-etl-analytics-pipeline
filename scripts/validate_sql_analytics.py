"""
SQL Analytics Validation Script
===============================
Executes and validates all SQL analytical queries in the sql/ directory
against the cleaned e-commerce database output.
"""

from pathlib import Path
import sqlite3
import time
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SQL_DIR = PROJECT_ROOT / "sql"
DB_PATH = PROJECT_ROOT / "output" / "ecommerce.db"


def run_sql_validation():
    print("==================================================================")
    print("         E-COMMERCE SQL ANALYTICS VALIDATION SUITE               ")
    print("==================================================================")

    if not DB_PATH.exists():
        print(f"ERROR: Database file not found at {DB_PATH}.")
        print("Please run 'python pipeline.py' first to generate the cleaned database.")
        return False

    sql_files = sorted([f for f in SQL_DIR.glob("*.sql")])

    if not sql_files:
        print(f"ERROR: No SQL query files found in {SQL_DIR}.")
        return False

    print(f"Found {len(sql_files)} SQL query files to validate.\n")

    conn = sqlite3.connect(DB_PATH)
    passed_count = 0
    failed_count = 0

    for idx, sql_file in enumerate(sql_files, start=1):
        print(f"[{idx}/{len(sql_files)}] Validating {sql_file.name}...")
        raw_sql = sql_file.read_text(encoding="utf-8")

        # Split multi-statement SQL files (e.g. 08_delivery_and_returns.sql) by semicolon
        statements = [stmt.strip() for stmt in raw_sql.split(";") if stmt.strip()]

        start_time = time.time()
        try:
            for s_idx, stmt in enumerate(statements, start=1):
                df = pd.read_sql_query(stmt, conn)
                print(f"   Statement {s_idx}: Executed successfully ({len(df)} rows returned)")
                if not df.empty:
                    preview = df.head(3).to_string(index=False)
                    print("   Preview:")
                    for line in preview.split("\n"):
                        print(f"     {line}")
                print()

            elapsed = (time.time() - start_time) * 1000
            print(f"   STATUS: PASSED ({elapsed:.2f} ms)\n")
            passed_count += 1
        except Exception as err:
            print(f"   STATUS: FAILED - Error: {err}\n")
            failed_count += 1

    conn.close()

    print("==================================================================")
    print(f" VALIDATION SUMMARY: {passed_count} PASSED, {failed_count} FAILED")
    print("==================================================================")
    return failed_count == 0


if __name__ == "__main__":
    success = run_sql_validation()
    exit(0 if success else 1)
