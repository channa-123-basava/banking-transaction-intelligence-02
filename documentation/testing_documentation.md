# Testing & Verification Documentation

- **Test Directories:**
  - `tests/` — `15` unit + integration tests across Missions 01–05, DB DDL/mocked loader, all 7 rules, and pipeline rerun idempotency.
  - `member1_master_data/tests/` — `27` unit tests for master validators and CLI modes.
  - `data/test_fixtures/` — Isolated `100%` synthetic edge-case fixtures separated strictly from `Data/Raw/` and `final_handover/`.
- **Verified Latest Run:**
  ```powershell
  C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe -B -m pytest -v tests/ member1_master_data/tests/
  ```
  Result: **42 passed, 0 failed** (`4.88s`).
- **Detailed Reports:** [unit_test_report.md](../reports/unit_test_report.md), [integration_test_report.md](../reports/integration_test_report.md), [final_test_summary.md](../reports/final_test_summary.md).
