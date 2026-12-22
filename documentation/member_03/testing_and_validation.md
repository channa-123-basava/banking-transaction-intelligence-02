# Member 03 Testing & Validation

- **Automated Tests Run:** `pytest -v tests/test_03_database_sql.py` -> **3 passed, 0 failed** (`Python 3.14.2`).
  1. `test_mysql_schema_and_indexes_constraints`: Confirmed all 4 tables, FKs, `CHECK (transaction_amount > 0)`, nullable contact columns, and >= 7 index DDL statements.
  2. `test_all_15_sql_investigation_scripts_exist`: Confirmed all 15 numbered `.sql` files (`01`–`15`) exist and parse cleanly.
  3. `test_null_helper_and_loader_idempotency_with_mocked_pymysql`: Verified blank string -> `None` (`NULL`), `ON DUPLICATE KEY UPDATE` syntax, verification CSV generation, and all 15 query executions under mocked `pymysql`.
- **Live MySQL Environment Status:** Running `python database/seed_or_load_data.py` on this workstation returned exit code `1` with clear message `Access denied for user 'root'@'localhost' (using password: NO)` because `.env` with local MySQL credentials or Docker Desktop Engine must be provided by the operator. Per strict integrity policy, MySQL was never silently replaced with SQLite and no fake query CSVs were generated.
