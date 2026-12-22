# Member 03 Individual Contribution Report

## 1. Member Overview

- **Member:** Member 3 — **MySQL Database & SQL Investigation**
- **Assigned Responsibility:** Normalized MySQL relational database design (`Banking_Transaction_System`), constraint & index enforcement, idempotent data seeding with clean `NULL` handling, source-vs-database row count reconciliation, and 15 SQL analytical investigation queries.
- **Why This Component Is Needed:** CSV files alone lack relational enforcement (`Customers -> Accounts -> Transactions`, `Branches -> Accounts`) and indexed analytical querying. Persisting clean records into MySQL guarantees data integrity and powers repeatable SQL investigation.

## 2. Summary of Deliverables Built

1. **Relational MySQL DDL (`database/`):**
   - `schema.sql` — creates `Banking_Transaction_System` with `utf8mb4_unicode_ci`.
   - `create_tables.sql` — defines `Branches`, `Customers`, `Accounts`, and `Transactions` with primary keys, foreign keys (`ON DELETE RESTRICT`), domain `CHECK` constraints (`account_type`, `account_status`, `transaction_type`, `transaction_mode`, `transaction_status`, `transaction_amount > 0`), and `NULL` allowance for customer emails/phones.
   - `indexes.sql` — secondary and composite indexes for query performance.
2. **Idempotent Python-MySQL Loader (`src/member_03_database_sql/mysql_pipeline.py` & `database/seed_or_load_data.py`):**
   - Uses `.env` environment variables (`MySQLConfig.from_env()`), creates indexes idempotently via `information_schema.STATISTICS`, loads tables via `INSERT ... ON DUPLICATE KEY UPDATE`, verifies source vs database row counts, and runs all 15 investigation queries.
3. **15 SQL Investigation Scripts (`database/queries/01..15.sql`):**
   - Answers all 15 hackathon investigative requirements (`01_total_transactions_per_account.sql` through `15_accounts_activity_increased_mom.sql`).
4. **Reproducible MySQL Container Option (`docker-compose.yml`):**
   - Official `mysql:8.0.39` setup alongside native Windows MySQL 8.0 support without silently substituting SQLite.
