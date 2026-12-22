# Member 03 Screenshot Evidence Checklist

Pending manual screen captures once operator configures `.env` or runs `docker compose up -d` (do not fabricate images):

1. `M03_schema_and_tables_created.png` — MySQL Workbench / CLI showing `SHOW TABLES` in `Banking_Transaction_System`.
2. `M03_seed_verification_counts.png` — Terminal execution of `python database/seed_or_load_data.py` displaying `Branches=12, Customers=320, Accounts=418, Transactions=1258`.
3. `M03_sql_query_results.png` — Selected outputs from `database/queries/01..15.sql` (`reports/mission_03/queries/*.csv`).
4. `M03_pytest_passed.png` — Output of `pytest -v tests/test_03_database_sql.py` (3/3 passed).
