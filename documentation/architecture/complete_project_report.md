# Banking Transaction Intelligence & Suspicious Activity Investigation System — Complete Project Report

## 1. Executive Summary

This HCL Real-Time Model Hackathon (Day 02) project transforms raw banking exports (`320` customers, `420` accounts, `12` branches, `1,503` transactions) into an auditable relational database, a 15-query SQL investigation suite, a seven-rule suspicious activity detection engine (`R01`–`R07`), and a Power BI analytics model.

Every pipeline output maintains strict record-count reconciliation and preserves rejected/quarantined artifacts rather than deleting anomalous records silently.

## 2. Repository & Dataset Audit Findings

- **Raw Source Files (`Data/Raw/`):** Preserved unmodified on `main` (`customers.csv`: `320`, `accounts.csv`: `420`, `branches.csv`: `12`, `transactions.csv`: `1,503`).
- **Prepared Handover (`final_handover/`):** Verified exact parity with `origin/main:output/final_handover/` (`clean_customers.csv`: `320`, `clean_accounts.csv`: `418`, `clean_branches.csv`: `12`, `invalid_accounts.csv`: `2`, `final_transactions.csv`: `1,258`, `quarantined_transactions.csv`: `3`).
- **Team Attribution Reconciliation:**
  - `day02/siddiq` (**Member 1 — Mohammad Siddiq Shaik**): Master data inspection, modular validation/cleaning suite, pytest test coverage, Word report, architecture diagram (`S21`) and Member 1 evidence (`S01`–`S10`).
  - `day02/premchand` (**Member 2 — Premchand**, merged into `origin/main` via PR `#1`): Raw dataset package (`Data/Raw/`), 8 transaction ETL & quality scripts (`Python/*.py`), and prepared handover package (`output/final_handover/`).
  - **Members 3, 4, 5:** Completed end-to-end modules on `main` (`src/member_03_database_sql/`, `database/`, `src/member_04_suspicious_detection/`, `src/member_05_dashboard/`, `dashboard/`) labeled accurately as Member 3 (MySQL & SQL), Member 4 (Suspicious Detection), and Member 5 (Dashboard & Integration) because `day02/channabasava`, `day02/ukesh`, and `day02/charan` on GitHub contained only the initial `README.md`.

## 3. Pipeline Implementation & Verified Execution Results

### Mission 01 — Master Data Cleaning (`src/member_01_master_data/master_pipeline.py`)
- Processed `12` branches -> `12` clean, `0` invalid.
- Processed `320` customers -> `320` clean, `0` invalid (`2` customers retained with SQL `NULL` `email`/`phone_number`).
- Processed `420` accounts -> `418` clean, `2` invalid (`ACC00011` referencing missing `CUST9999`; `ACC00021` branch mismatch), while retaining `1` valid overdraft negative balance (`ACC00016`: `-3,493.85`).
- Verified `100%` row-count and primary-key parity against `final_handover/`.

### Mission 02 — Restartable Transaction ETL (`src/member_02_transaction_etl/transaction_etl.py`)
- Stage 1: `1,503` raw transactions -> `2` exact duplicates removed -> `1,501` unique rows.
- Stage 2: Isolated `6` incomplete records and `234` invalid/inactive-review records (`227` on `Inactive`/`Blocked` accounts preserved separately in `inactive_blocked_transactions.csv` for Rule `R06` + `7` amount/attribute failures including `TXN000101` `-1250.0`, `TXN000102` `-500.0`, `TXN000103` `0.0`), leaving `1,261` clean pre-final rows.
- Stage 3: Quarantined `3` rows (`2x TXN000009` conflicting amounts `2950.0` vs `4500.0`; `1x TXN001418` referencing rejected `ACC00011`), yielding **exactly `1,258` MySQL-ready transactions** matching `final_handover/final_transactions.csv`.

### Mission 03 — MySQL Database & SQL Investigation (`database/`, `src/member_03_database_sql/`)
- Delivered normalized MySQL 8.0 DDL (`Branches`, `Customers`, `Accounts`, `Transactions`), `CHECK` constraints, foreign keys, performance indexes, `15` SQL investigation scripts, and idempotent loader `database/seed_or_load_data.py`.
- **Execution Environment Note:** Local `MySQL80` requires `.env` password credentials (default passwordless `root` returned `ERROR 1045`) and Docker Desktop Engine is currently stopped. Consistent with strict integrity rules, SQLite was *not* substituted and live query CSVs were *not* fabricated.

### Mission 04 — Seven-Rule Suspicious Detection (`src/member_04_suspicious_detection/detection_engine.py`)
Evaluated `1,485` transactions (`1,258` accepted + `227` inactive/blocked review) using `config/detection_rules.yaml` and `config/location_coordinates.csv`:
- **R01 (High-Value >= INR 50,000):** `8` alerts (`3` accounts; `FINAL_ACCEPTED` stream)
- **R02 (Rapid <= 10 min):** `16` alerts (`4` accepted + `12` review; `2` accounts)
- **R03 (High Daily Frequency > 10/day):** `12` alerts (`ACC00025`: `12` tx on `2026-12-15` in `ETL_INACTIVE_BLOCKED_REVIEW`)
- **R04 (Geographical Anomaly):** `5` alerts (`4` accepted + `1` review; `0` pairs missing coordinates)
- **R05 (>=2 Failed Then Success):** `7` alerts (`7` accounts in `FINAL_ACCEPTED`)
- **R06 (Inactive/Blocked Account Attempt):** `227` alerts (`56` accounts in `ETL_INACTIVE_BLOCKED_REVIEW`)
- **R07 (Unusual Debit Spike >= 3x Peer Mean & >= INR 10,000):** `11` alerts (`10` accepted + `1` review)
- **Total Risk Distribution:** `255` flagged transactions across `76` unique accounts — **`19` High Risk** (`6` accounts, `INR 387,545.15`), **`223` Medium Risk** (`66` accounts, `INR 500,460.48`), **`13` Low Risk** (`8` accounts, `INR 577,243.62`).

### Mission 05 — Power BI Dashboard Preparation (`src/member_05_dashboard/dashboard_prep.py`, `dashboard/`)
- Generated all `14` star-schema & pre-aggregated CSV datasets (`1,258` transactions, `INR 2,481,814.84` debit, `INR 884,042.03` credit, `108` failed, `255` alerts, `6` high-risk accounts), DAX measures, and layout instructions. Power BI Desktop is not installed, so no `.pbix` file was generated.

## 4. Known Environment Prerequisites

1. Run Python scripts with Python 3.14 (`C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe`).
2. Supply MySQL credentials via `.env` (copied from `.env.example`) or start Docker Desktop and run `docker compose up -d` to populate `Banking_Transaction_System` and generate the 15 Mission 03 CSV query exports.
3. Open `dashboard/datasets/*.csv` in Power BI Desktop on a Windows machine with Power BI Desktop installed to save the interactive `.pbix` workbook.
