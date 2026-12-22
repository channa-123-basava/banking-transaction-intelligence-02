# Member 03 Actual Output & Script References

- DDL & Indexing Scripts:
  - [database/schema.sql](../../../database/schema.sql)
  - [database/create_tables.sql](../../../database/create_tables.sql)
  - [database/indexes.sql](../../../database/indexes.sql)
- Python Seeder & Verification Module:
  - [database/seed_or_load_data.py](../../../database/seed_or_load_data.py)
  - [src/member_03_database_sql/mysql_pipeline.py](../../../src/member_03_database_sql/mysql_pipeline.py)
- 15 SQL Investigation Scripts: [database/queries/](../../../database/queries/) (`01_total_transactions_per_account.sql` .. `15_accounts_activity_increased_mom.sql`)
- Live Query Export Target (`reports/mission_03/`): Generated immediately upon running `seed_or_load_data.py` with active MySQL credentials in `.env` or Docker Compose (`demo/outputs/03_database/mysql_execution_status.json` currently records verified environment status honestly without synthetic DB fabrication).
