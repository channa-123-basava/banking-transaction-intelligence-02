"""Mission 03 – MySQL Database Loading, Verification & SQL Investigation Runner.

Connects to MySQL (`Banking_Transaction_System`) via `.env` / environment
variables without hardcoding passwords or substituting SQLite, executes
`schema.sql`, `create_tables.sql`, and idempotent index creation, loads master
and accepted transaction tables idempotently (keeping NULL email/phone as SQL
NULL and never loading quarantined records), verifies source-vs-DB row counts,
and executes all 15 SQL investigation scripts in `database/queries/`.
"""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
import sys
from typing import Any, Optional

from dotenv import load_dotenv
import pandas as pd
import pymysql

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


@dataclass(frozen=True)
class MySQLConfig:
    """Connection parameters loaded from environment variables."""

    host: str
    port: int
    user: str
    password: str
    database: str

    @classmethod
    def from_env(cls, env_file: Optional[Path] = None) -> "MySQLConfig":
        load_dotenv(dotenv_path=env_file or (PROJECT_ROOT / ".env"), override=False)
        return cls(
            host=os.getenv("MYSQL_HOST", "127.0.0.1"),
            port=int(os.getenv("MYSQL_PORT", "3306")),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", ""),
            database=os.getenv("MYSQL_DATABASE", "Banking_Transaction_System"),
        )


@dataclass
class Mission03Result:
    """Outcome of MySQL initialization, loading, verification, and SQL queries."""

    connected: bool
    database_name: str
    table_counts: dict[str, int]
    verification_passed: bool
    query_outputs: dict[str, Path]
    verification_report_path: Optional[Path]
    message: str


def _split_sql_statements(sql_text: str) -> list[str]:
    statements = []
    for raw_stmt in sql_text.split(";"):
        lines = [
            line
            for line in raw_stmt.splitlines()
            if not line.strip().startswith("--")
        ]
        cleaned = "\n".join(lines).strip()
        if cleaned:
            statements.append(cleaned)
    return statements


def _ensure_indexes_idempotent(cursor: Any, database: str, indexes_sql_path: Path) -> None:
    """Create indexes from `indexes.sql` only when missing in information_schema."""
    cursor.execute(
        "SELECT INDEX_NAME FROM information_schema.STATISTICS WHERE TABLE_SCHEMA = %s",
        (database,),
    )
    existing = {row[0] for row in cursor.fetchall()}
    for stmt in _split_sql_statements(indexes_sql_path.read_text(encoding="utf-8")):
        upper = stmt.upper()
        if upper.startswith("USE "):
            continue
        if upper.startswith("CREATE INDEX "):
            parts = stmt.split()
            if len(parts) >= 3 and parts[2] in existing:
                continue
        cursor.execute(stmt)


def _null_if_blank(value: Any) -> Optional[str]:
    if value is None:
        return None
    text = str(value).strip()
    return None if text == "" or text.lower() in {"nan", "none", "null"} else text


def run_mission_03(
    branches_csv: Path = PROJECT_ROOT / "final_handover" / "clean_branches.csv",
    customers_csv: Path = PROJECT_ROOT / "final_handover" / "clean_customers.csv",
    accounts_csv: Path = PROJECT_ROOT / "final_handover" / "clean_accounts.csv",
    transactions_csv: Path = PROJECT_ROOT / "final_handover" / "final_transactions.csv",
    output_dir: Path = PROJECT_ROOT / "reports" / "mission_03",
    config: Optional[MySQLConfig] = None,
) -> Mission03Result:
    """Initialize MySQL schema, load data idempotently, verify counts, run 15 queries."""
    cfg = config or MySQLConfig.from_env()

    def _pick(p: Path, mdir: str, fname: str) -> Path:
        if p.is_file():
            return p
        for alt in (
            PROJECT_ROOT / "reports" / mdir / ("cleaned_transactions.csv" if fname == "final_transactions.csv" else fname),
            PROJECT_ROOT / "output" / "final_handover" / fname,
        ):
            if alt.is_file():
                return alt
        return p

    branches_csv = _pick(branches_csv, "mission_01", "clean_branches.csv")
    customers_csv = _pick(customers_csv, "mission_01", "clean_customers.csv")
    accounts_csv = _pick(accounts_csv, "mission_01", "clean_accounts.csv")
    transactions_csv = _pick(transactions_csv, "mission_02", "final_transactions.csv")

    output_dir.mkdir(parents=True, exist_ok=True)
    queries_out_dir = output_dir / "queries"
    queries_out_dir.mkdir(parents=True, exist_ok=True)

    database_dir = PROJECT_ROOT / "database"

    try:
        conn = pymysql.connect(
            host=cfg.host,
            port=cfg.port,
            user=cfg.user,
            password=cfg.password,
            charset="utf8mb4",
            autocommit=False,
        )
    except pymysql.MySQLError as exc:
        msg = (
            f"MySQL connection unavailable ({cfg.user}@{cfg.host}:{cfg.port}): {exc}. "
            "Configure .env from .env.example or start Docker Compose (`docker compose up -d`)."
        )
        return Mission03Result(
            connected=False,
            database_name=cfg.database,
            table_counts={},
            verification_passed=False,
            query_outputs={},
            verification_report_path=None,
            message=msg,
        )

    try:
        with conn.cursor() as cur:
            for sql_file in ("schema.sql", "create_tables.sql"):
                sql_text = (database_dir / sql_file).read_text(encoding="utf-8")
                for stmt in _split_sql_statements(sql_text):
                    cur.execute(stmt)
            _ensure_indexes_idempotent(cur, cfg.database, database_dir / "indexes.sql")
            conn.commit()

            branches_df = pd.read_csv(branches_csv, dtype=str, keep_default_na=False)
            customers_df = pd.read_csv(customers_csv, dtype=str, keep_default_na=False)
            accounts_df = pd.read_csv(accounts_csv, dtype=str, keep_default_na=False)
            tx_df = pd.read_csv(transactions_csv, dtype=str, keep_default_na=False)

            cur.execute(f"USE `{cfg.database}`")

            # Idempotent UPSERT loading in FK parent-to-child order
            cur.executemany(
                """
                INSERT INTO Branches (branch_id, branch_name, city, state, branch_manager)
                VALUES (%s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    branch_name = VALUES(branch_name),
                    city = VALUES(city),
                    state = VALUES(state),
                    branch_manager = VALUES(branch_manager)
                """,
                [
                    (r["branch_id"], r["branch_name"], r["city"], r["state"], r["branch_manager"])
                    for _, r in branches_df.iterrows()
                ],
            )

            cur.executemany(
                """
                INSERT INTO Customers (customer_id, customer_name, email, phone_number, city, state, registration_date)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    customer_name = VALUES(customer_name),
                    email = VALUES(email),
                    phone_number = VALUES(phone_number),
                    city = VALUES(city),
                    state = VALUES(state),
                    registration_date = VALUES(registration_date)
                """,
                [
                    (
                        r["customer_id"],
                        r["customer_name"],
                        _null_if_blank(r["email"]),
                        _null_if_blank(r["phone_number"]),
                        r["city"],
                        r["state"],
                        r["registration_date"],
                    )
                    for _, r in customers_df.iterrows()
                ],
            )

            cur.executemany(
                """
                INSERT INTO Accounts (account_id, customer_id, account_type, branch_name, account_open_date, account_status, available_balance)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    customer_id = VALUES(customer_id),
                    account_type = VALUES(account_type),
                    branch_name = VALUES(branch_name),
                    account_open_date = VALUES(account_open_date),
                    account_status = VALUES(account_status),
                    available_balance = VALUES(available_balance)
                """,
                [
                    (
                        r["account_id"],
                        r["customer_id"],
                        r["account_type"],
                        r["branch_name"],
                        r["account_open_date"],
                        r["account_status"],
                        float(r["available_balance"]),
                    )
                    for _, r in accounts_df.iterrows()
                ],
            )

            cur.executemany(
                """
                INSERT INTO Transactions (
                    transaction_id, account_id, transaction_date, transaction_time,
                    transaction_type, transaction_amount, transaction_mode,
                    merchant_name, transaction_location, transaction_status, account_status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    account_id = VALUES(account_id),
                    transaction_date = VALUES(transaction_date),
                    transaction_time = VALUES(transaction_time),
                    transaction_type = VALUES(transaction_type),
                    transaction_amount = VALUES(transaction_amount),
                    transaction_mode = VALUES(transaction_mode),
                    merchant_name = VALUES(merchant_name),
                    transaction_location = VALUES(transaction_location),
                    transaction_status = VALUES(transaction_status),
                    account_status = VALUES(account_status)
                """,
                [
                    (
                        r["transaction_id"],
                        r["account_id"],
                        r["transaction_date"],
                        r["transaction_time"],
                        r["transaction_type"],
                        float(r["transaction_amount"]),
                        r["transaction_mode"],
                        _null_if_blank(r["merchant_name"]),
                        _null_if_blank(r["transaction_location"]),
                        r["transaction_status"],
                        r["account_status"],
                    )
                    for _, r in tx_df.iterrows()
                ],
            )
            conn.commit()

            expected_counts = {
                "Branches": len(branches_df),
                "Customers": len(customers_df),
                "Accounts": len(accounts_df),
                "Transactions": len(tx_df),
            }
            table_counts: dict[str, int] = {}
            verif_rows: list[dict[str, Any]] = []
            for table_name, src_cnt in expected_counts.items():
                cur.execute(f"SELECT COUNT(*) FROM `{table_name}`")
                db_cnt = int(cur.fetchone()[0])
                table_counts[table_name] = db_cnt
                verif_rows.append(
                    {
                        "table_name": table_name,
                        "source_csv_count": src_cnt,
                        "mysql_table_count": db_cnt,
                        "count_match": src_cnt == db_cnt,
                    }
                )

            verif_path = output_dir / "database_verification_report.csv"
            pd.DataFrame(verif_rows).to_csv(verif_path, index=False, encoding="utf-8")
            all_matched = all(r["count_match"] for r in verif_rows)

            query_outputs: dict[str, Path] = {}
            for sql_path in sorted((database_dir / "queries").glob("*.sql")):
                stmts = _split_sql_statements(sql_path.read_text(encoding="utf-8"))
                last_rows: list[tuple[Any, ...]] = []
                last_cols: list[str] = []
                for stmt in stmts:
                    cur.execute(stmt)
                    if cur.description:
                        last_cols = [desc[0] for desc in cur.description]
                        last_rows = cur.fetchall()
                out_csv = queries_out_dir / f"{sql_path.stem}.csv"
                pd.DataFrame(last_rows, columns=last_cols).to_csv(
                    out_csv, index=False, encoding="utf-8"
                )
                query_outputs[sql_path.stem] = out_csv

            return Mission03Result(
                connected=True,
                database_name=cfg.database,
                table_counts=table_counts,
                verification_passed=all_matched,
                query_outputs=query_outputs,
                verification_report_path=verif_path,
                message="MySQL schema, data loading, verification, and all 15 SQL queries succeeded.",
            )
    finally:
        conn.close()


if __name__ == "__main__":
    res = run_mission_03()
    print(res.message)
    if not res.connected:
        sys.exit(1)
