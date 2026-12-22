# Member 05 Testing & Validation

- **Automated Integration Tests Run:** `pytest -v tests/test_05_dashboard_and_integration.py` -> **Passed** (`Python 3.14.2`), confirming:
  - Generation of all `14` Power BI CSV files from upstream outputs.
  - KPI counts match ETL and Detection outputs identically across consecutive reruns (idempotent restart recovery).
- **Canonical Dashboard Execution Output (`src/member_05_dashboard/dashboard_prep.py`):**
  - `total_transaction_count`: `1258`
  - `total_debit_amount`: `2481814.84`
  - `total_credit_amount`: `884042.03`
  - `failed_transactions`: `108`
  - `suspicious_transactions`: `255`
  - `high_risk_accounts`: `6`
- **Power BI Binary Limitation:** Power BI Desktop is not installed on the build host, so `.pbix` visual rendering could not be executed locally; no `.pbix` binary was fabricated.
