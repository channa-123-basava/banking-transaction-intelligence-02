# Testing and Verification Documentation

## Test Suites Across the Repository

- `tests/` — `20` unit, database constraint, seven-rule detection, integration/recovery, Excel generation (`openpyxl`), and Streamlit `AppTest` verification cases.
- `member1_master_data/tests/` — `27` unit tests for master data schema, email/phone regexes, dates, overdrafts, and FK validation.
- `risk_analytics/tests/` — `10` unit tests covering risk rules, scoring, and classification bands.
- `data/test_fixtures/` — Isolated `100%` synthetic edge-case fixtures kept separate from `Data/Raw/` and `output/final_handover/`.

## Latest Verified Run

```powershell
C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe -B -m pytest -v tests/ member1_master_data/tests/ risk_analytics/tests/
```
- **Outcome:** **57 passed, 0 failed** (`14.34s`).
- Detailed reports: [unit_test_report.md](../reports/unit_test_report.md), [integration_test_report.md](../reports/integration_test_report.md), [final_test_summary.md](../reports/final_test_summary.md).
