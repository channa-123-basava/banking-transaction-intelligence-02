# Member 02 Execution Steps (Windows)

```powershell
$py = "C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe"

# Run unified restartable Transaction ETL
& $py src/member_02_transaction_etl/transaction_etl.py

# Inspect ETL reconciliation & quarantine log
Get-Content reports/mission_02/etl_processing_summary.csv
Get-Content reports/mission_02/quarantined_transactions.csv

# Run Transaction ETL unit & canonical parity tests
& $py -m pytest -v tests/test_02_transaction_etl.py
```
