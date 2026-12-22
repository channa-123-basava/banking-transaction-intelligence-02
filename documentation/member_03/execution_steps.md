# Member 03 Execution Steps (Windows)

```powershell
$py = "C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe"

# 1. Configure database credentials (one-time setup)
Copy-Item .env.example .env
# Edit .env with your local MySQL root/user password, OR start Docker Desktop and run:
# docker compose up -d

# 2. Create Banking_Transaction_System tables, indexes, load idempotently, and run all 15 queries
& $py database/seed_or_load_data.py

# 3. Inspect verification report & SQL query outputs
Get-Content reports/mission_03/database_verification_report.csv
Get-ChildItem reports/mission_03/queries/*.csv

# 4. Run Database DDL & Mock Idempotency Tests (runs offline without live DB)
& $py -m pytest -v tests/test_03_database_sql.py
```
