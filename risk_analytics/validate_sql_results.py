
from pathlib import Path
from getpass import getpass

import pandas as pd
import mysql.connector


OUTPUT_DIR = Path(__file__).resolve().parent / "output"


def validate_results():

    print("PYTHON VS MYSQL VALIDATION")
    print("=" * 50)

    # Load previously generated Python results
    python_results = pd.read_csv(
        OUTPUT_DIR / "transaction_risk_scores.csv"
    )

    # Connect to local MySQL database
    connection = mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password=getpass("Enter MySQL password: "),
        database="Banking_Transaction_System"
    )

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                transaction_id,
                R01, R02, R03, R04,
                R05, R06, R07, R08,
                rules_triggered,
                suspicious_flag,
                risk_score,
                risk_level
            FROM m4_risk_classification
        """)

        sql_results = pd.DataFrame(cursor.fetchall())

    finally:
        cursor.close()
        connection.close()

    print("Python records:", len(python_results))
    print("MySQL records :", len(sql_results))

    if len(python_results) != 1258 or len(sql_results) != 1258:
        raise AssertionError("Unexpected transaction count")

    # Columns to compare
    columns = [
        "R01", "R02", "R03", "R04",
        "R05", "R06", "R07", "R08",
        "rules_triggered",
        "suspicious_flag",
        "risk_score",
        "risk_level"
    ]

    # Make Boolean and numeric formats consistent
    for column in columns:
        if column != "risk_level":
            python_results[column] = (
                python_results[column].astype(int)
            )

            sql_results[column] = (
                sql_results[column].astype(int)
            )

    # Match Python and SQL rows by transaction ID
    comparison = python_results.merge(
        sql_results,
        on="transaction_id",
        how="outer",
        suffixes=("_python", "_sql"),
        indicator=True,
        validate="one_to_one"
    )

    unmatched = (comparison["_merge"] != "both").sum()

    print("Unmatched transaction IDs:", unmatched)

    if unmatched != 0:
        raise AssertionError("Transaction IDs do not match")

    # Compare all risk-related columns
    validation_results = []

    for column in columns:

        mismatches = (
            comparison[f"{column}_python"]
            != comparison[f"{column}_sql"]
        )

        mismatch_count = int(mismatches.sum())

        validation_results.append({
            "column": column,
            "matched_records": len(comparison) - mismatch_count,
            "mismatched_records": mismatch_count,
            "status": "PASS" if mismatch_count == 0 else "FAIL"
        })

    report = pd.DataFrame(validation_results)

    print("\nVALIDATION REPORT")
    print(report.to_string(index=False))

    report.to_csv(
        OUTPUT_DIR / "python_mysql_validation.csv",
        index=False
    )

    if (report["status"] == "PASS").all():
        print("\nSUCCESS: Python and MySQL results match!")
    else:
        raise AssertionError(
            "Differences found between Python and MySQL"
        )


if __name__ == "__main__":
    validate_results()
