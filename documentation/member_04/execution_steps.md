# Member 04 Execution Steps (Windows)

```powershell
$py = "C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe"

# Run 7-Rule Suspicious Activity Detection Engine
& $py src/member_04_suspicious_detection/detection_engine.py

# View Rule Trigger Summary & Risk Breakdown
Get-Content reports/mission_04/detection_rule_summary.csv
Get-Content reports/mission_04/risk_classification_report.csv

# Run Independent 7-Rule Automated Unit Tests
& $py -m pytest -v tests/test_04_detection_rules.py
```
