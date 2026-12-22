# Installation & Execution Guide (Windows)

## 1. Prerequisites

- **Python 3.14** (or 3.11+ with packages from `requirements.txt`):
  Verified interpreter on this workstation:
  ```powershell
  $py = "C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe"
  & $py --version
  ```
- **Dependencies:** `pandas`, `PyYAML`, `pymysql`, `python-dotenv`, `pytest`, `python-docx`, `openpyxl`, `matplotlib`
  ```powershell
  & $py -m pip install -r requirements.txt
  ```
- **MySQL 8.0+ (for Mission 03 Live Database & SQL Investigation):**
  - Option A (Local Windows MySQL Server): Copy `.env.example` to `.env` and fill in `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE=Banking_Transaction_System`.
  - Option B (Docker Compose MySQL 8.0.39):
    ```powershell
    docker compose up -d
    ```
    Then configure `.env` with `MYSQL_PORT=3307`, `MYSQL_USER=banking_user`, `MYSQL_PASSWORD=...` matching `docker-compose.yml` / `.env`.

## 2. Running Individual Modules

```powershell
$py = "C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe"

# Mission 01 - Master Data Cleaning & Handover Comparison
& $py src/member_01_master_data/master_pipeline.py

# Mission 02 - Restartable Transaction ETL
& $py src/member_02_transaction_etl/transaction_etl.py

# Mission 03 - MySQL Schema, Data Seed, Count Verification & 15 Queries (requires configured .env / running MySQL)
& $py database/seed_or_load_data.py

# Mission 04 - 7-Rule Suspicious Activity Detection Engine
& $py src/member_04_suspicious_detection/detection_engine.py

# Mission 05 - Power BI Dataset Preparation (14 CSV marts)
& $py src/member_05_dashboard/dashboard_prep.py
```

## 3. Running the Complete End-to-End Demo

```powershell
$py = "C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe"
& $py demo/run_demo.py
```

To run Stages 1–9 strictly *requiring* MySQL pass/fail enforcement (e.g., after configuring `.env`), pass `--require-mysql`:
```powershell
& $py demo/run_demo.py --require-mysql
```

## 4. Running Automated Tests

```powershell
$py = "C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe"
& $py -m pytest -v tests/ member1_master_data/tests/
```
