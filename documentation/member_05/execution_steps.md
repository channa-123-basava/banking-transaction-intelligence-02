# Member 05 Execution Steps (Windows)

```powershell
$py = "C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe"

# 1. Generate all 14 Power BI CSV datasets
& $py src/member_05_dashboard/dashboard_prep.py

# 2. Run the complete 9-stage integrated demo across Members 1-5
& $py demo/run_demo.py

# 3. Verify dashboard KPI summary
Get-Content dashboard/datasets/kpi_summary.csv

# 4. Run end-to-end integration & rerun idempotency tests
& $py -m pytest -v tests/test_05_dashboard_and_integration.py
```

For Power BI `.pbix` creation steps on a machine with Power BI Desktop installed, follow [dashboard/powerbi/README.md](../../dashboard/powerbi/README.md).
