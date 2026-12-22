# Member 03 Technical Implementation

## 1. Problem Solved

Enforces strict relational integrity across cleaned master and transaction entities while handling edge cases (`2` legitimate NULL emails/phones, negative overdraft balances on `Accounts`, strict quarantine blocking of `TXN000009` and `TXN001418`, and zero-duplication retry loading).

## 2. Important Files & Functions

- `database/schema.sql` & `database/create_tables.sql`: 4-table normalized InnoDB DDL.
- `database/indexes.sql`: Analytical indexes across FK columns, `(account_id, transaction_date)`, `transaction_status`, `transaction_mode`, and `transaction_location`.
- `src/member_03_database_sql/mysql_pipeline.py`:
  - `MySQLConfig.from_env()` — loads credentials cleanly via `python-dotenv` without hardcoding secrets.
  - `_null_if_blank()` — converts blank CSV strings (`""`, `"nan"`, `"NULL"`) to Python `None` so MySQL stores genuine SQL `NULL`.
  - `_ensure_indexes_idempotent()` — inspects `information_schema.STATISTICS` before creating indexes.
  - `run_mission_03()` — runs DDL, executes parent-to-child `ON DUPLICATE KEY UPDATE` inserts (`Branches -> Customers -> Accounts -> Transactions`), reconciles `SELECT COUNT(*)` against CSV counts into `database_verification_report.csv`, and exports all 15 SQL query CSVs.
- `database/seed_or_load_data.py`: CLI entry point for Mission 03.

## 3. Connection to Other Members

- **Consumes from Member 1 & 2:** `clean_branches.csv` (`12`), `clean_customers.csv` (`320`), `clean_accounts.csv` (`418`), `cleaned_transactions.csv` (`1,258`). Never touches `quarantined_transactions.csv`.
- **Supports Member 4 & 5:** Database investigation outputs and validated relational tables align directly with Power BI models and risk reviews.
