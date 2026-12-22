"""Automated Unit Tests — Mission 03: MySQL Schema Constraints, SQL Queries & Loader Idempotency."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pandas as pd

from src.member_03_database_sql.mysql_pipeline import (
    MySQLConfig,
    _null_if_blank,
    _split_sql_statements,
    run_mission_03,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_DIR = PROJECT_ROOT / "database"


def test_mysql_schema_and_indexes_constraints() -> None:
    """Validates DDL primary keys, foreign keys, CHECK constraints, NULL email/phone, and indexes."""
    schema_sql = (DATABASE_DIR / "schema.sql").read_text(encoding="utf-8")
    tables_sql = (DATABASE_DIR / "create_tables.sql").read_text(encoding="utf-8")
    indexes_sql = (DATABASE_DIR / "indexes.sql").read_text(encoding="utf-8")

    assert "CREATE DATABASE IF NOT EXISTS Banking_Transaction_System" in schema_sql
    for tbl in ("Branches", "Customers", "Accounts", "Transactions"):
        assert f"CREATE TABLE IF NOT EXISTS {tbl}" in tables_sql

    # FK & integrity constraints
    assert "FOREIGN KEY (customer_id) REFERENCES Customers (customer_id)" in tables_sql
    assert "FOREIGN KEY (branch_name) REFERENCES Branches (branch_name)" in tables_sql
    assert "FOREIGN KEY (account_id) REFERENCES Accounts (account_id)" in tables_sql
    assert "CHECK (transaction_amount > 0)" in tables_sql
    assert "email VARCHAR(160) NULL" in tables_sql
    assert "phone_number VARCHAR(25) NULL" in tables_sql
    assert len(_split_sql_statements(indexes_sql)) >= 7


def test_all_15_sql_investigation_scripts_exist() -> None:
    """Confirms all 15 numbered SQL investigation scripts are present and non-empty."""
    sql_files = sorted((DATABASE_DIR / "queries").glob("*.sql"))
    assert len(sql_files) == 15
    prefixes = [f.name[:2] for f in sql_files]
    assert prefixes == [f"{i:02d}" for i in range(1, 16)]
    for sf in sql_files:
        assert len(_split_sql_statements(sf.read_text(encoding="utf-8"))) >= 1


def test_null_helper_and_loader_idempotency_with_mocked_pymysql(tmp_path: Path) -> None:
    """Verifies ON DUPLICATE KEY UPDATE idempotency, NULL handling, and count reconciliation."""
    assert _null_if_blank("") is None
    assert _null_if_blank("nan") is None
    assert _null_if_blank("user@example.com") == "user@example.com"

    b_csv = tmp_path / "branches.csv"
    c_csv = tmp_path / "customers.csv"
    a_csv = tmp_path / "accounts.csv"
    t_csv = tmp_path / "tx.csv"

    b_csv.write_text("branch_id,branch_name,city,state,branch_manager\nB1,Branch1,City,State,Mgr\n", encoding="utf-8")
    c_csv.write_text("customer_id,customer_name,email,phone_number,city,state,registration_date\nC1,Cust1,,,City,State,2024-01-01\n", encoding="utf-8")
    a_csv.write_text("account_id,customer_id,account_type,branch_name,account_open_date,account_status,available_balance\nA1,C1,savings,Branch1,2025-01-01,active,-50.00\n", encoding="utf-8")
    t_csv.write_text("transaction_id,account_id,transaction_date,transaction_time,transaction_type,transaction_amount,transaction_mode,merchant_name,transaction_location,transaction_status,account_status\nT1,A1,2026-10-01,10:00:00,debit,100.00,upi,M1,Bengaluru,success,active\n", encoding="utf-8")

    import itertools

    mock_cur = MagicMock()
    mock_cur.__enter__ = MagicMock(return_value=mock_cur)
    mock_cur.__exit__ = MagicMock(return_value=False)

    mock_cur.fetchall.side_effect = itertools.chain([[]], itertools.repeat([("row1",)]))
    mock_cur.fetchone.side_effect = [(1,), (1,), (1,), (1,)]
    mock_cur.description = [("col1",)]

    mock_conn = MagicMock()
    mock_conn.cursor.return_value = mock_cur

    cfg = MySQLConfig(host="127.0.0.1", port=3306, user="u", password="p", database="Banking_Transaction_System")
    out_dir = tmp_path / "m3_out"
    with patch("src.member_03_database_sql.mysql_pipeline.pymysql.connect", return_value=mock_conn):
        res = run_mission_03(
            branches_csv=b_csv,
            customers_csv=c_csv,
            accounts_csv=a_csv,
            transactions_csv=t_csv,
            output_dir=out_dir,
            config=cfg,
        )

    assert res.connected is True
    assert res.verification_passed is True
    assert res.table_counts == {"Branches": 1, "Customers": 1, "Accounts": 1, "Transactions": 1}
    assert len(res.query_outputs) == 15
    assert (out_dir / "database_verification_report.csv").is_file()

    # Check NULL preservation in Customers batch & ON DUPLICATE KEY UPDATE presence
    cust_call = mock_cur.executemany.call_args_list[1]
    assert "ON DUPLICATE KEY UPDATE" in cust_call[0][0]
    assert cust_call[0][1][0][2] is None  # blank email -> SQL NULL
    assert cust_call[0][1][0][3] is None  # blank phone -> SQL NULL
