# Overall System Architecture

## 1. End-to-End Architecture Overview

**Banking Transaction Intelligence and Data Engineering** connects modular Python data engineering, relational MySQL storage, SQL analytics, configurable rule-based detection, and interactive web + Excel reporting into one traceable pipeline.

```text
Banking Datasets
       |
       v
Data Ingestion & Quality Audit
       |
       v
Master Data Management (Customers: 320, Accounts: 418 clean / 2 invalid, Branches: 12)
       |
       v
Transaction Processing and ETL (1,503 -> 1,258 accepted, 3 quarantined, 227 inactive/blocked review)
       |
       v
Data Validation & Record Reconciliation
       |
       v
Banking Database Management (MySQL: Banking_Transaction_System)
       |
       +--------------------+
       |                    |
       v                    v
SQL Investigation     Suspicious Activity
and Analytics         Detection (R01-R07)
       |                    |
       +---------+----------+
                 |
                 v
           Risk Analysis
        (High / Medium / Low)
                 |
                 v
        Investigation Reports
                 |
                 v
 Interactive Dashboard (Streamlit + Plotly) & Excel Reporting (8-Sheet Workbook)
```

## 2. Visual System Diagram (Mermaid)

```mermaid
flowchart TD
    RAW["Banking Datasets (Data/Raw/: 320 Customers, 420 Accounts, 12 Branches, 1,503 Transactions)"] --> INGEST["Data Ingestion & Schema Inspection"]
    INGEST --> MDM["Master Data Management (320 Customers, 418 Clean Accounts, 12 Branches)"]
    MDM -->|"2 Rejected Accounts (ACC00011, ACC00021)"| INV_M1["invalid_master_records.csv"]
    MDM --> ETL["Transaction Processing and ETL"]
    ETL -->|"1,258 Accepted Active-Account Transactions"| VAL["Data Validation & Reconciliation"]
    ETL -->|"3 Quarantined (TXN000009 x2, TXN001418)"| QUAR["quarantined_transactions.csv"]
    ETL -->|"227 Inactive/Blocked Held for Review"| R06_STREAM["inactive_blocked_transactions.csv"]
    VAL --> MYSQL["Banking Database Management (MySQL Banking_Transaction_System)"]
    MYSQL --> SQL_Q["SQL Investigation and Analytics (15 Queries)"]
    VAL --> SAD["Suspicious Activity Detection (Rules R01-R07)"]
    R06_STREAM --> SAD
    SAD --> RISK["Risk Analysis (255 Distinct Flagged Tx / 286 Rule Hits / 76 Accounts)"]
    SQL_Q --> REP["Validated Outputs & Investigation Reports"]
    RISK --> REP
    REP --> DASH["Interactive Dashboard (Streamlit) & 8-Sheet Excel Workbook"]
```

## 3. End-to-End Flow Explained

1. **Banking Datasets & Ingestion:** Raw CSV exports (`customers.csv`, `accounts.csv`, `branches.csv`, `transactions.csv`) and the curated handover baseline are audited read-only.
2. **Master Data Management:** Standardizes text and dates, preserves legitimate missing customer emails/phones as SQL `NULL` (`2` customers) and legitimate overdraft balances (`ACC00016` = `-3,493.85`), and separates `ACC00011` and `ACC00021` into `invalid_master_records.csv`.
3. **Transaction Processing and ETL:** Deduplicates exact rows (`2` removed -> `1,501`), isolates `6` incomplete records and `7` attribute/amount errors, separates `227` Inactive/Blocked account attempts into `inactive_blocked_transactions.csv` for anomaly screening, quarantines `3` disputed/broken-FK transactions (`2x TXN000009`, `TXN001418`), and exports `1,258` MySQL-ready transactions.
4. **Banking Database Management & SQL Investigation:** Creates the normalized four-table MySQL schema (`Branches`, `Customers`, `Accounts`, `Transactions`), loads verified records idempotently (`Branches=12, Customers=320, Accounts=418, Transactions=1,258`), and runs `15` SQL analytical queries.
5. **Suspicious Activity Detection & Risk Analysis:** Evaluates all seven configurable rules (`R01`–`R07`), separates `255` distinct flagged transactions from `286` individual rule hits (zero double-counting), and scores `76` unique accounts (`6` High Risk, `63` Medium Risk, `7` Low Risk) solely as investigation leads.
6. **Interactive Dashboard & Excel Reporting:** Delivers zero-config analytics via a 5-section Streamlit + Plotly web application (`dashboard/app.py`) and an 8-sheet XlsxWriter Excel dashboard (`dashboard/Banking_Transaction_Intelligence_Dashboard.xlsx`), alongside the 14 star-schema CSV datasets.
