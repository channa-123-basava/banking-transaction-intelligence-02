# Member 01 Execution Steps (Windows)

```powershell
$py = "C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe"

# 1. Inspect raw master datasets read-only (standalone Member 1 utility)
& $py member1_master_data/inspect_master_data.py --input-dir Data/Raw --output-dir reports/mission_01

# 2. Execute integrated Mission 01 Master Cleaning + Handover Parity Check
& $py src/member_01_master_data/master_pipeline.py

# 3. Inspect generated summary and handover parity check
Get-Content reports/mission_01/master_cleaning_summary.csv
Get-Content reports/mission_01/handover_comparison_report.csv

# 4. Run Member 1 tests
& $py -m pytest -v tests/test_01_master_data.py member1_master_data/tests/test_master_data.py
```
