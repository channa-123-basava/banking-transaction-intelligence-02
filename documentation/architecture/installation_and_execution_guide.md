# Installation and Execution Guide (Windows)

## 1. Prerequisites

- **Python 3.14** (or 3.11+) with dependencies from `requirements.txt`:
  ```powershell
  $py = "C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe"
  & $py -m pip install -r requirements.txt
  ```
- **MySQL 8.0+ (for Banking Database Management & SQL Investigation):**
  - Copy `.env.example` to `.env` and set `MYSQL_HOST`, `MYSQL_PORT` (`3306` local MySQL or `3307` Docker Compose), `MYSQL_USER`, `MYSQL_PASSWORD` / `MYSQL_ROOT_PASSWORD`, `MYSQL_DATABASE=Banking_Transaction_System`.
  - To run containerized MySQL via Docker:
    ```powershell
    docker compose up -d
    ```

## 2. One-Command Interactive Dashboard + Excel Launch

```powershell
powershell -ExecutionPolicy Bypass -File dashboard/run_dashboard.ps1
```

Validates dependencies and dataset parity, generates/refreshes `dashboard/Banking_Transaction_Intelligence_Dashboard.xlsx`, starts Streamlit, and opens `http://localhost:8501`.

## 3. Running Pipeline Modules Individually

```powershell
$py = "C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe"

# Master Data Management (Cleaning & Parity)
& $py src/member_01_master_data/master_pipeline.py

# Transaction Processing and ETL
& $py src/member_02_transaction_etl/transaction_etl.py

# Banking Database Management & SQL Investigation (15 Queries)
& $py database/seed_or_load_data.py

# Suspicious Activity Detection & Risk Analysis (Rules R01-R07)
& $py src/member_04_suspicious_detection/detection_engine.py

# Dashboard Star-Schema CSV Preparation
& $py src/member_05_dashboard/dashboard_prep.py

# Generate Formatted 8-Sheet Excel Workbook Directly
& $py dashboard/excel_generator.py
```

## 4. End-to-End Pipeline Orchestrator & Automated Tests

```powershell
# Complete 9-stage integrated demonstration
& $py demo/run_demo.py

# Run complete automated test suite across all modules
& $py -m pytest -v tests/ member1_master_data/tests/ risk_analytics/tests/
```
