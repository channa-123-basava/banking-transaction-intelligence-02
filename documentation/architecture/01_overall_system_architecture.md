# Overall System Architecture

## 1. End-to-End Architecture Overview

The **Banking Transaction Intelligence and Data Engineering** platform connects five modular engineering components into one traceable analytical workflow — moving raw banking CSV files through validation, transactional ETL, relational persistence, SQL investigation, seven-rule suspicious activity detection, and interactive Power BI monitoring.

```text
Banking Datasets
       |
       v
Data Ingestion
       |
       v
Master Data Cleaning
       |
       v
Transaction ETL
       |
       v
Data Validation
       |
       v
MySQL Database
       |
       +--------------------+
       |                    |
       v                    v
SQL Investigation     Suspicious Activity
                           Detection Engine
       |                    |
       +---------+----------+
                 |
                 v
        Risk Classification
                 |
                 v
        Investigation Reports
                 |
                 v
         Power BI Dashboard
```

## 2. Visual System Diagram (Mermaid)

```mermaid
flowchart TD
    RAW["Banking Datasets (Data/Raw/: 320 Customers, 420 Accounts, 12 Branches, 1,503 Transactions)"] --> INGEST["Data Ingestion & Schema Inspection (config/pipeline_config.yaml)"]
    INGEST --> M1["Mission 01: Master Data Cleaning (src/member_01_master_data/master_pipeline.py)"]
    M1 -->|"12 Clean Branches, 320 Clean Customers, 418 Clean Accounts"| M2["Mission 02: Transaction ETL (src/member_02_transaction_etl/transaction_etl.py)"]
    M1 -->|"2 Rejected Accounts: ACC00011, ACC00021"| INV_M1["invalid_master_records.csv"]
    M2 -->|"1,258 Accepted Active-Account Transactions"| VAL["Data Validation & Handover Parity Verification"]
    M2 -->|"3 Quarantined Rows (2x TXN000009, 1x TXN001418)"| QUAR["quarantined_transactions.csv"]
    M2 -->|"227 Inactive/Blocked Attempts Held for Review"| R06_STREAM["inactive_blocked_transactions.csv"]
    VAL --> MYSQL["Mission 03: MySQL Banking_Transaction_System (database/seed_or_load_data.py)"]
    MYSQL --> SQL_Q["15 SQL Investigation Queries (database/queries/01..15.sql)"]
    VAL --> M4["Mission 04: 7-Rule Suspicious Activity Detection Engine (src/member_04_suspicious_detection/)"]
    R06_STREAM --> M4
    M4 --> RISK["Risk Classification Engine (Low / Medium / High Risk)"]
    SQL_Q --> REP["Investigation Reports (reports/mission_03/ & reports/mission_04/)"]
    RISK --> REP
    REP --> PBI["Mission 05: Power BI Dashboard Data Marts & DAX (src/member_05_dashboard/ -> dashboard/)"]
```

## 3. Plain-English Walkthrough of the Pipeline

1. **Banking Datasets & Ingestion:** Raw CSV exports (`customers.csv`, `accounts.csv`, `branches.csv`, `transactions.csv`) plus the curated handover baseline (`final_handover/`) are read read-only without mutating source files.
2. **Master Data Cleaning (Member 1):** Standardizes text and dates, preserves legitimate missing customer emails/phones as SQL `NULL` (2 customers) and legitimate negative balances for review (`ACC00016` = `-3,493.85`), and separates `ACC00011` (missing `CUST9999`) and `ACC00021` (branch mismatch) into `invalid_master_records.csv`.
3. **Transaction ETL (Member 2):** Removes exact duplicates (`2` of `1,503` rows -> `1,501`), isolates `6` incomplete records and invalid rows, separates `227` transactions belonging to Inactive/Blocked accounts so Rule `R06` can investigate them, quarantines `2x TXN000009` (conflicting duplicate amounts) and `TXN001418` (referencing rejected `ACC00011`), and outputs `1,258` clean transactions ready for MySQL.
4. **MySQL Database & SQL Investigation (Member 3):** Creates the normalized four-table MySQL schema (`Branches`, `Customers`, `Accounts`, `Transactions`) with primary/foreign keys, `CHECK` constraints, and indexes, loads records idempotently (`INSERT ... ON DUPLICATE KEY UPDATE`), and executes 15 SQL investigation queries.
5. **Suspicious Activity Detection Engine (Member 4):** Evaluates all seven configurable rules (`R01`–`R07`) across accepted and inactive/blocked review streams, scores each flagged event (`Low Risk`, `Medium Risk`, `High Risk`), and emphasizes that every alert is an investigation lead — never automated proof of fraud.
6. **Power BI Dashboard (Member 5):** Transforms clean dimensions, accepted facts, detection alerts, and pre-aggregated charts into `14` Power BI-ready datasets in `dashboard/datasets/` paired with verified DAX measures.
