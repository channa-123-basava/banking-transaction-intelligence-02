# Banking Transaction Intelligence and Data Engineering — Complete Project Report

## 1. Executive Summary

**Banking Transaction Intelligence and Data Engineering** transforms raw banking exports (`320` customers, `420` accounts, `12` branches, `1,503` transactions) into an auditable MySQL relational database (`Banking_Transaction_System`), a `15`-query SQL analytical investigation suite, a configurable seven-rule suspicious activity detection engine (`R01`–`R07`), an interactive Streamlit + Plotly web dashboard, and a multi-sheet Excel reporting workbook.

Every stage enforces exact record conservation and separates invalid or quarantined entries transparently without silent deletion.

## 2. Functional Pipeline Architecture & Verified Execution Results

### 1. Master Data Management (`src/member_01_master_data/`, `member1_master_data/`)
- Processed `12` branches -> `12` clean, `0` invalid.
- Processed `320` customers -> `320` clean, `0` invalid (`2` customers preserved with legitimate SQL `NULL` email/phone).
- Processed `420` accounts -> `418` clean, `2` invalid (`ACC00011` referencing missing `CUST9999`; `ACC00021` branch mismatch), while retaining `1` valid overdraft negative balance (`ACC00016`: `-3,493.85`).
- Verified `100%` row-count and primary-key parity against `output/final_handover/`.

### 2. Transaction Processing and ETL (`src/member_02_transaction_etl/`, `Python/`)
- **Deduplication:** `1,503` raw transactions -> `2` exact duplicates removed -> `1,501` unique rows.
- **Validation & Stream Segregation:** Isolated `6` incomplete records and `234` invalid/review records (`227` attempts on `Inactive`/`Blocked` accounts preserved separately in `inactive_blocked_transactions.csv` for Rule `R06` + `7` attribute/amount errors including `TXN000101` `-1250.0`, `TXN000102` `-500.0`, `TXN000103` `0.0`), leaving `1,261` clean pre-final rows.
- **Quarantine Isolation:** Isolated `3` rows (`2x TXN000009` conflicting amounts `2950.0` vs `4500.0`; `1x TXN001418` referencing rejected `ACC00011`), yielding **exactly `1,258` MySQL-ready transactions** matching `output/final_handover/final_transactions.csv` with SHA-256 checkpointing (`etl_run_checkpoint.json`).

### 3. Banking Database Management & SQL Investigation (`database/`, `src/member_03_database_sql/`, `Member_3_Database_Engineering/`)
- Created MySQL 8.0 normalized relational database `Banking_Transaction_System` (`Branches`, `Customers`, `Accounts`, `Transactions`) with foreign keys, `CHECK` constraints, and analytical indexes.
- Verified source-to-database row count reconciliation (`Branches: 12/12`, `Customers: 320/320`, `Accounts: 418/418`, `Transactions: 1258/1258` — all `count_match = True`).
- Executed all **`15` SQL investigation scripts** (`01_total_transactions_per_account.csv` through `15_accounts_activity_increased_mom.csv`), stored in `reports/mission_03/` and `demo/outputs/03_database/queries/`.

### 4. Suspicious Activity Detection & Risk Analysis (`src/member_04_suspicious_detection/`, `risk_analytics/`)
Evaluated `1,485` transactions (`1,258 FINAL_ACCEPTED` + `227 ETL_INACTIVE_BLOCKED_REVIEW`) using `config/detection_rules.yaml` and `config/location_coordinates.csv`:
- **R01 (`>= INR 50,000`):** `8` alerts (`3` accounts)
- **R02 (`<= 10 min` rapid consecutive):** `16` alerts (`4` accepted + `12` review; `2` accounts)
- **R03 (`> 10` daily transactions):** `12` alerts (`ACC00025` on `2026-12-15`)
- **R04 (`> 150 km`, `<= 120 min`, `> 500 km/h`):** `5` alerts (`4` accepted + `1` review; `0` pairs missing coordinates)
- **R05 (`>= 2` failed then success):** `7` alerts (`7` accounts)
- **R06 (`Inactive`/`Blocked` account attempt):** `227` alerts (`56` accounts)
- **R07 (`>= 3.0x` peer debit mean & `>= INR 10,000`):** `11` alerts (`10` accepted + `1` review)
- **Deduplicated Summary:** **`255` distinct flagged transactions** (`28` accepted + `227` review) triggering **`286` individual rule alerts** across **`76` unique accounts** (`6` High Risk, `63` Medium Risk, `7` Low Risk by account max tier). Flagged alerts indicate investigation priority — **never proof of fraud**.

### 5. Interactive Dashboard and Reporting (`dashboard/`, `src/member_05_dashboard/`)
- **Automated Streamlit Web Dashboard (`dashboard/app.py`):** Five tabs with dynamic filters, reconciliation checks, Plotly charts, and downloadable CSVs.
- **Automated Excel Workbook (`dashboard/Banking_Transaction_Intelligence_Dashboard.xlsx`):** Eight formatted sheets with KPI cards, embedded Excel charts, conditional risk fills, and AutoFilters.
- **BI Star-Schema Marts (`dashboard/datasets/`):** All `14` Power BI-ready CSV datasets plus DAX formulas (`dax_measures.dax`) and model guides.
