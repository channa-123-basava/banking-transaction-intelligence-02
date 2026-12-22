# Banking Transaction Intelligence and Data Engineering

An end-to-end banking data engineering, MySQL analytics, suspicious activity detection, and interactive business intelligence platform built with **Python**, **Pandas**, **MySQL**, **SQL**, **Streamlit**, **Plotly**, and **XlsxWriter**.

![Banking Transaction Intelligence Dashboard](dashboard/screenshots/streamlit_executive_overview.png)

---

## 1. Project Overview

**Banking Transaction Intelligence and Data Engineering** converts raw customer, branch, account, and ledger CSV exports into a validated MySQL relational database (`Banking_Transaction_System`), executes `15` SQL investigative queries, evaluates seven configurable suspicious-activity rules (`R01`–`R07`), scores account-level risk tiers, and surfaces interactive analytics automatically through a **5-section Streamlit + Plotly web dashboard** and an **8-worksheet Excel workbook** without manual chart configuration.

---

## 2. Problem Statement

Raw banking datasets commonly contain structural defects and behavioral risk signals that break naive downstream reporting:
- Dangling account foreign keys and invalid branch references (`ACC00011` referencing missing customer `CUST9999`; `ACC00021` mapped to an unknown branch).
- Conflicting duplicate transactions (`TXN000009` appearing with two different amounts) and transactions referencing rejected accounts (`TXN001418`).
- False-positive rejections when legitimate overdraft current/savings balances (`ACC00016`) or legitimate nullable contact fields (`2` customers missing email/phone) are filtered rigidly.
- Hidden behavioral risk patterns across accepted accounts and `227` attempts against Inactive or Blocked accounts (velocity bursts, impossible geographic travel, consecutive failures followed by success, and abnormal debit spikes).

---

## 3. Objectives

1. Enforce deterministic **Master Data Management** across customers, accounts, and branches while preserving legitimate edge cases (`SQL NULL` contacts and valid negative overdraft balances).
2. Execute a restartable, checkpointed **Transaction Processing and ETL** pipeline guaranteeing exact record-count conservation and audit quarantine preservation.
3. Build a normalized MySQL database (**Banking Database Management**) enforcing primary/foreign keys, domain `CHECK` constraints, and indexes, loaded idempotently via `INSERT ... ON DUPLICATE KEY UPDATE`.
4. Deliver **SQL Investigation and Analytics** answering `15` operational and risk questions directly from verified MySQL tables.
5. Detect suspicious behavior across seven configurable rules (**Suspicious Activity Detection**) and compute transparent, explainable **Risk Analysis** scores marked strictly as investigation priorities rather than proof of fraud.
6. Provide zero-setup **Interactive Dashboard and Reporting** via an automated Streamlit web app, an 8-sheet XlsxWriter workbook, and refresh-ready star-schema CSV datasets.

---

## 4. Technology Stack

| Functional Layer | Technologies Used | Purpose |
| :--- | :--- | :--- |
| **Core Data Engineering** | Python `3.14.2`, Pandas `3.0.2`, PyYAML, python-dotenv | Schema inspection, validation, ETL deduplication, SHA-256 checkpointing, and risk scoring |
| **Banking Database Management** | MySQL `8.0`, SQL, PyMySQL `1.2.4`, Docker Compose | Normalized 4-table DDL (`Banking_Transaction_System`), constraints, indexes, idempotent UPSERT loader, and `15` SQL scripts |
| **Interactive Web Dashboard** | Streamlit `1.69.0`, Plotly `7.2.0` | Automated 5-tab analytics UI with dynamic filters, cross-dataset validation checks, and CSV downloads |
| **Excel & BI Reporting** | XlsxWriter `3.3.7`, OpenPyXL `3.1.5`, DAX | Programmatic 8-sheet formatted workbook (`Banking_Transaction_Intelligence_Dashboard.xlsx`) and `14` BI star-schema CSV marts |
| **Quality Assurance** | pytest `9.2.0` | `57` automated unit, constraint, rule, live-UI `AppTest`, Excel validation, and rerun-recovery tests |

---

## 5. System Architecture

```text
Banking Datasets (Data/Raw/: 320 Customers, 420 Accounts, 12 Branches, 1,503 Transactions)
       |
       v
Master Data Management (320 Clean Customers, 418 Clean Accounts + 2 Rejected, 12 Clean Branches)
       |
       v
Transaction Processing and ETL (1,503 -> 1,258 Accepted, 3 Quarantined, 227 Inactive/Blocked Review)
       |
       v
Data Validation & Record Reconciliation
       |
       v
Banking Database Management (MySQL Banking_Transaction_System: 12 / 320 / 418 / 1,258 Verified)
       |
       +--------------------+
       |                    |
       v                    v
SQL Investigation     Suspicious Activity
and Analytics         Detection (R01-R07)
(15 Queries Exported) (255 Distinct Flagged Tx / 286 Rule Hits)
       |                    |
       +---------+----------+
                 |
                 v
           Risk Analysis (76 Unique Accounts: 6 High / 63 Medium / 7 Low Risk)
                 |
                 v
 Interactive Dashboard (Streamlit + Plotly) & Excel Reporting (8-Sheet Workbook)
```

Detailed architecture diagrams: [documentation/architecture/01_overall_system_architecture.md](documentation/architecture/01_overall_system_architecture.md)

---

## 6. Dataset Overview

| Dataset | Stage | Records | Integrity & Handling Notes |
| :--- | :--- | ---: | :--- |
| `Data/Raw/branches.csv` | Raw Input | 12 | `12` unique standardized branches across `8` cities |
| `Data/Raw/customers.csv` | Raw Input | 320 | `2` customers have legitimate missing email/phone preserved as SQL `NULL` |
| `Data/Raw/accounts.csv` | Raw Input | 420 | `418` valid (`ACC00016` negative overdraft retained); `2` rejected (`ACC00011`, `ACC00021`) |
| `Data/Raw/transactions.csv` | Raw Input | 1,503 | Reconciles completely across deduplication, triage, inactive review hold, and quarantine |
| `output/final_handover/` | Prepared Handover | `12 / 320 / 418 / 1,258` | Canonical baseline verified with `100%` primary-key parity |

Full dataset audit and reconciliation: [reports/dataset_audit_report.md](reports/dataset_audit_report.md) and [reports/dataset_reconciliation_report.md](reports/dataset_reconciliation_report.md)

---

## 7. Data Cleaning and Validation

**Master Data Management** (`src/member_01_master_data/master_pipeline.py` and `member1_master_data/`):
- Validates schemas, whitespace, Indian cities/states, ISO dates, email/phone patterns (allowing intentional SQL `NULL` entries), numeric balances, and cross-table foreign keys (`Accounts -> Customers`, `Accounts -> Branches`).
- Separates invalid records (`ACC00011`, `ACC00021`) into [invalid_master_records.csv](reports/mission_01/invalid_master_records.csv) while preserving overdraft account `ACC00016` (`-3,493.85`) for review.
- Achieves `100%` row-count and primary-key set parity with `output/final_handover/`.

---

## 8. Transaction Processing and ETL

**Transaction Processing and ETL** (`src/member_02_transaction_etl/transaction_etl.py` and `Python/`):
- **Stage 1 (Exact Deduplication):** `1,503` raw rows -> `-2` exact byte clones -> `1,501` records.
- **Stage 2 (Validation & Triage):** Separates `6` incomplete records and `234` Stage 2 review/invalid records (`227` Inactive/Blocked attempts stored cleanly in `inactive_blocked_transactions.csv` for Rule `R06` + `7` attribute/non-positive amount anomalies including `TXN000101` `-1250.0`, `TXN000102` `-500.0`, `TXN000103` `0.0`), yielding `1,261` clean pre-final records.
- **Stage 3 (Quarantine Isolation):** Quarantines `3` rows (`2x TXN000009` conflicting amounts `2950.0` vs `4500.0` and `1x TXN001418` referencing rejected `ACC00011`) -> **`1,258` final accepted transactions**.
- Stores SHA-256 input checksums and reconciliation flags (`reconciliation_passed=True`) in `reports/mission_02/etl_run_checkpoint.json`.

---

## 9. MySQL Database Design

**Banking Database Management** (`database/` and `src/member_03_database_sql/mysql_pipeline.py`):
- Implements MySQL database **`Banking_Transaction_System`** (`database/schema.sql`, `database/create_tables.sql`, `database/indexes.sql`) across `Branches`, `Customers`, `Accounts`, and `Transactions`.
- Enforces `PRIMARY KEY`, `FOREIGN KEY ... ON DELETE RESTRICT`, `CHECK` constraints (`account_type`, `account_status`, `transaction_type`, `transaction_mode`, `transaction_status`, `transaction_amount > 0`), and secondary/composite indexes.
- Seeds records idempotently using `INSERT ... ON DUPLICATE KEY UPDATE`, verifying exact source-to-database counts in [database_verification_report.csv](reports/mission_03/database_verification_report.csv):
  - `Branches`: `12` / `12` (`True`)
  - `Customers`: `320` / `320` (`True`, preserving SQL `NULL` contacts)
  - `Accounts`: `418` / `418` (`True`)
  - `Transactions`: `1,258` / `1,258` (`True`)

---

## 10. SQL Investigation

**SQL Investigation and Analytics** (`database/queries/01..15.sql` -> `reports/mission_03/`):
All `15` analytical queries executed cleanly against live MySQL `Banking_Transaction_System`:
1. Total transactions performed by each account (`01_total_transactions_per_account.csv`)
2. Top 10 accounts by transaction count (`02_top_10_accounts_by_transaction_count.csv`)
3. Total debit amount per customer (`03_total_debit_amount_per_customer.csv`)
4. Total credit amount per customer (`04_total_credit_amount_per_customer.csv`)
5. Transaction activity by payment mode (`05_transaction_activity_by_payment_mode.csv`)
6. Branch-wise transaction activity (`06_branch_wise_transaction_activity.csv`)
7. Failed transactions by account (`07_failed_transactions_by_account.csv`)
8. Accounts with unusually high daily debit amounts (`08_accounts_unusually_high_daily_debit.csv`)
9. Accounts without any transactions (`09_accounts_without_transactions.csv`)
10. Daily transaction trends (`10_daily_transaction_trends.csv`)
11. Monthly transaction trends (`11_monthly_transaction_trends.csv`)
12. Customers with highest transaction activity (`12_customers_highest_transaction_activity.csv`)
13. Transactions across different locations (`13_transactions_across_locations.csv`)
14. Accounts with repeated failed transactions (`14_accounts_repeated_failed_transactions.csv`)
15. Accounts whose activity increased compared with the previous month (`15_accounts_activity_increased_mom.csv`)

---

## 11. Suspicious Activity Detection

**Suspicious Activity Detection** (`src/member_04_suspicious_detection/detection_engine.py`, configured via `config/detection_rules.yaml` and `config/location_coordinates.csv`):

| Rule ID | Condition | Accepted Stream Alerts | Inactive/Blocked Review Alerts | Total Alerts |
| :--- | :--- | ---: | ---: | ---: |
| **R01** | High-value transaction (`>= INR 50,000`) | 8 | 0 | 8 |
| **R02** | Rapid consecutive transactions (`<= 10 min`) | 4 | 12 | 16 |
| **R03** | High daily transaction frequency (`> 10` per day) | 0 | 12 | 12 |
| **R04** | Geographical anomaly (`> 150 km`, `<= 120 min`, `> 500 km/h`) | 4 | 1 | 5 |
| **R05** | Repeated failed transactions (`>= 2`) followed by success | 7 | 0 | 7 |
| **R06** | Transaction attempted on `Inactive` or `Blocked` account | 0 | 227 | 227 |
| **R07** | Unusual debit spike (`>= 3.0x` peer mean & `>= INR 10,000`) | 10 | 1 | 11 |
| **Total Individual Rule Triggers** | Sum across all `7` rules (`R04 Not Evaluable = 0`) | **33** | **253** | **286** |

*(Additional standalone SQL/Python rule exploration modules are also preserved under `risk_analytics/`.)*

---

## 12. Risk Classification

**Risk Analysis** (`reports/mission_04/risk_classification_report.csv` & `account_risk_summary.csv`):
- Prevents multi-rule double-counting: `286` individual rule hits resolve to **`255` distinct flagged transactions** (`28 FINAL_ACCEPTED` + `227 ETL_INACTIVE_BLOCKED_REVIEW`) across **`76` unique accounts**.
- **Transaction-Level Risk Distribution (`255` Distinct Flagged Transactions):**
  - **High Risk (Score `>= 55`):** `19` transactions (`INR 387,545.15`, `7.45%`)
  - **Medium Risk (Score `30–54`):** `223` transactions (`INR 500,460.48`, `87.45%`)
  - **Low Risk (Score `0–29`):** `13` transactions (`INR 577,243.62`, `5.10%`)
- **Account-Level Max Risk Escalation (`76` Unique Accounts):** `6` High Risk (`ACC00025`, `ACC00146`, `ACC00057`, `ACC00318`, `ACC00031`, `ACC00255`), `63` Medium Risk, `7` Low Risk.
- **Compliance Notice:** *Every flagged alert indicates investigation priority, NOT proof of fraud.*

---

## 13. Interactive Analytics Dashboard

**Interactive Dashboard and Reporting** (`dashboard/app.py`, `dashboard/components/`, `dashboard/utils/`):
- Built with **Streamlit `1.69.0` + Plotly `7.2.0` + Pandas `3.0.2`** loading live repository CSV outputs with zero manual chart configuration.
- **Five Analytical Sections:**
  1. **Executive Overview:** Reconciled KPIs (`1,258` accepted transactions, `INR 2,481,814.84` debit, `INR 884,042.03` credit, `108` failed, `255` distinct flagged tx / `286` rule triggers, `6` high-risk accounts), Daily & Monthly trends, plus expandable cross-dataset validation check report.
  2. **Transaction Analytics:** Payment mode distribution (`UPI`, `IMPS`, `CARD`, `NEFT`, `ATM` + failures), Top 10 active accounts, Branch-wise volume, and filtered CSV download.
  3. **Suspicious Activity Monitoring:** `R01`–`R07` breakdown across streams, compliance banner, searchable Investigation Table (`1,485` rows), and CSV export.
  4. **Risk Analysis:** Risk category distribution donut, `76`-account risk escalation scatter matrix, and downloadable priority queue.
  5. **Customer & Branch Analytics:** `320` clean customers by city/state, `418` accounts by type/status (highlighting retained overdrafts), `12` branches, and quarantine/reconciliation audit logs.
- **Global Sidebar Filters:** Transaction Date Range, Branch, Payment Mode, Risk Category, and Data Stream (`FINAL_ACCEPTED` vs `ETL_INACTIVE_BLOCKED_REVIEW`), plus one-click `.xlsx` workbook download.
- Guide & data-source reconciliation: [dashboard/README.md](dashboard/README.md), [dashboard/DASHBOARD_GUIDE.md](dashboard/DASHBOARD_GUIDE.md), and [dashboard/DATA_SOURCE_MAPPING.md](dashboard/DATA_SOURCE_MAPPING.md).

---

## 14. Excel Reporting

Generated automatically via [dashboard/excel_generator.py](dashboard/excel_generator.py) using **XlsxWriter**:
- **Output Workbook:** [dashboard/Banking_Transaction_Intelligence_Dashboard.xlsx](dashboard/Banking_Transaction_Intelligence_Dashboard.xlsx) (`212,164` bytes)
- **Eight Structured Worksheets:**
  1. `Executive Dashboard` — Formatted KPI cards, monthly summary, validation audit table, and Monthly Debit vs Credit column chart.
  2. `Transaction Analysis` — Payment modes + bar chart, Top 10 active accounts + bar chart, and `82`-day trend table.
  3. `Suspicious Activities` — `R01`–`R07` summary + stacked column chart + `255`-row alert table with risk conditional formatting.
  4. `Risk Analysis` — Risk tier breakdown + doughnut chart + `76`-row account risk table with risk score data bars.
  5. `Customer Analysis` — City geography + bar chart + `418`-row clean account directory.
  6. `Branch Analysis` — `12`-branch metrics + manager details + branch volume chart.
  7. `Data Quality` — Pipeline reconciliation summary, rejected accounts (`2`), quarantined transactions (`3`), and loaded source inventory.
  8. `Raw Data` — Frozen-header, AutoFiltered `1,485`-row full investigation table (`FINAL_ACCEPTED` + `ETL_INACTIVE_BLOCKED_REVIEW`).

---

## 15. Project Structure

```text
banking-transaction-intelligence-02/
├── config/                          # Pipeline config, detection thresholds YAML, verified city coordinates CSV
├── dashboard/                       # Streamlit web app, Plotly charts, data validator, XlsxWriter generator, datasets/, screenshots/
├── data/                            # Isolated synthetic edge-case test_fixtures/, pipeline data directories
├── Data/Raw/                        # Original immutable banking CSV exports (320 / 420 / 12 / 1,503)
├── database/                        # MySQL schema.sql, create_tables.sql, indexes.sql, seed_or_load_data.py, 15 SQL queries
├── demo/                            # 9-stage end-to-end runner (run_demo.py), config, outputs/01..05/, demo reports & script
├── documentation/                   # System architecture diagrams, complete report, installation/ETL/DB/detection/testing guides
├── Member_3_Database_Engineering/   # Additional MySQL DDL, investigation scripts, ER diagram (ER.png), Workbench screenshots
├── member1_master_data/             # Core master data validators, CLI inspection/cleaning tools & unit test suite
├── Python/                          # Transaction exploration, cleaning, validation & handover preparation scripts
├── output/final_handover/           # Canonical cleaned handover package & parity baseline
├── reports/                         # Audit, reconciliation, mission_01..04 outputs (incl. live MySQL queries), unit/integration test reports
├── risk_analytics/                  # Standalone Python + MySQL risk scoring & classification analytics + test suite
├── src/                             # Modular integrated packages across Master Data, ETL, MySQL, Detection & Dashboard Prep
├── tests/                           # Root unit, DB DDL, 7-rule detection, E2E pipeline integration, Excel & Streamlit tests
├── .streamlit/config.toml           # Streamlit corporate light theme configuration
├── docker-compose.yml               # MySQL 8.0 container setup
├── .env.example                     # Safe database configuration template
└── requirements.txt                 # Python dependencies
```

---

## 16. Installation and Execution

### Install Dependencies
```powershell
$py = "C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe"
& $py -m pip install -r requirements.txt
```

### One-Command Dashboard + Excel Launch (Recommended)
Validates dependencies and dataset integrity, refreshes `dashboard/Banking_Transaction_Intelligence_Dashboard.xlsx`, and opens the live interactive dashboard at `http://localhost:8501`:
```powershell
powershell -ExecutionPolicy Bypass -File dashboard/run_dashboard.ps1
```

### Run Complete 9-Stage End-to-End Pipeline
```powershell
$py = "C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe"
& $py demo/run_demo.py
```

### Configure & Seed MySQL Database (If Setting Up Fresh Instance)
```powershell
Copy-Item .env.example .env
# Edit .env with your local or Docker MySQL credentials, or start MySQL container:
docker compose up -d
& $py database/seed_or_load_data.py
```

---

## 17. Testing and Validation

Executed across all repository test suites after final edits:
```powershell
$py = "C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe"
& $py -B -m pytest -v tests/ member1_master_data/tests/ risk_analytics/tests/
```
- **Verified Result:** **`57 passed, 0 failed`** (`14.34s`, `1` harmless third-party `anyio` deprecation warning):
  - `tests/`: `20 passed` (Master parity, ETL reconciliation, MySQL DDL/mocked UPSERT idempotency, independent rules `R01`–`R07` + `Not Evaluable`, E2E rerun recovery, missing-dataset warnings, filter logic, Plotly builders, `8`-sheet `.xlsx` verification via `openpyxl`, and full Streamlit `AppTest`).
  - `member1_master_data/tests/`: `27 passed` (Master attribute, regex, schema, and integrity validators).
  - `risk_analytics/tests/`: `10 passed` (Risk rule evaluation, scoring, and classification tiers).
- Test reports: [unit_test_report.md](reports/unit_test_report.md), [integration_test_report.md](reports/integration_test_report.md), [final_test_summary.md](reports/final_test_summary.md).

---

## 18. Screenshots and Demonstration

- **Interactive Web Dashboard (Live Browser Verification):** [dashboard/screenshots/streamlit_executive_overview.png](dashboard/screenshots/streamlit_executive_overview.png)
- **Database ER Diagram & Live MySQL Evidence:** [ER.png](Member_3_Database_Engineering/ER_Diagram/ER.png) and Workbench verification screenshots in `Member_3_Database_Engineering/Screenshots/` (`02_Table_counts.webp`, `03_Integrity.webp`, `04_Indexes.webp`, `05_Final_Table_Counts.png`, `06_Final_Integrity_Checks.png`, `07_SQL_Execution_Success.png`).
- **System Architecture Visual:** [S21_architecture_diagram.png](screenshots/member1/S21_architecture_diagram.png)
- **Walkthrough Script:** [demo/video_demonstration_script.md](demo/video_demonstration_script.md)

---

## 19. Future Enhancements

- Automate continuous integration (`GitHub Actions`) running `pytest` and ephemeral `mysql:8.0` service checks on every pull request.
- Extend incremental watermarked ingestion (`transaction_id` + batch timestamp) beyond batch UPSERT loading for high-volume streaming feeds.
- Add role-based analyst case-assignment workflows for `High Risk` investigation alerts.

---

## 20. Conclusion

**Banking Transaction Intelligence and Data Engineering** delivers one cohesive, verifiable, and repeatable platform bridging raw banking CSV ingestion, Master Data Management, checkpointed Transaction ETL, live MySQL relational persistence with `15` SQL queries, configurable seven-rule anomaly detection, risk scoring, interactive Streamlit + Plotly analytics, and formatted 8-sheet Excel reporting.


## 21. Power BI Dashboard - Member 5

Nimmanapalli Ukesh Reddy developed the MySQL-connected Power BI dashboard.
See [Power BI documentation](POWER_BI_README.md) for execution and validation.
The Power BI report uses the standalone eight-rule risk_analytics implementation with 296 flagged accepted transactions. Its results are not directly comparable with the seven-rule integrated dashboard.
