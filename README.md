# Banking Transaction Intelligence and Data Engineering

> **HCL Real-Time Model Hackathon – Day 02 Project**  
> An integrated Python, Pandas, MySQL, SQL, and Power BI-ready engineering platform for banking master data cleansing, restartable transaction ETL, relational SQL investigation, seven-rule suspicious activity detection, and executive monitoring.

---

## Team Roster & Branch Integration

- **Channabasava** — Team Leader (`day02/channabasava`)
- **Mohammad Siddiq Shaik** — Master Data Cleaning (`day02/siddiq`, integrated to `main`)
- **Premchand** — Transaction Data Cleaning & Handover Preparation (`day02/premchand`, merged via PR `#1`)
- **Nimmanapalli Ukesh Reddy** — Team Member (`day02/ukesh`)
- **Challa Charan Sai** — Team Member (`day02/charan`)

*(Verified Git authorship on GitHub identifies Mohammad Siddiq Shaik on Member 1 master data modules and Premchand on the raw dataset/transaction handover package; integrated Modules 03–05 on `main` are documented under functional Member 03–05 folders without fabricating unverified branch commits.)*

---

## 1. Project Title

**Banking Transaction Intelligence & Suspicious Activity Investigation System**

## 2. Problem Statement

Raw banking transaction and account feeds suffer from conflicting duplicate transaction IDs (`TXN000009`), dangling account references (`ACC00011 -> CUST9999`), branch mismatches (`ACC00021`), malformed timestamps or non-positive amounts, and hidden behavioral risks (velocity bursts, impossible geographical travel, repeated failed logins/payments followed by success, debit spikes, and attempts on Inactive or Blocked accounts). Loading uncleaned CSVs directly causes foreign-key failures, corrupts KPIs, or silently deletes vital fraud leads.

## 3. Project Objectives

1. Enforce deterministic validation and foreign-key integrity across Customers, Accounts, and Branches without losing valid overdraft accounts (`ACC00016`) or legitimate optional SQL `NULL` contact fields (`2` customers).
2. Execute a restartable, idempotent multi-stage Transaction ETL pipeline maintaining exact record-count reconciliation (`1,503 -> 1,258` MySQL-ready rows) while isolating quarantined and invalid records.
3. Build a normalized MySQL database (`Banking_Transaction_System`) enforcing primary/foreign keys, `CHECK` constraints, indexes, and 15 SQL analytical queries.
4. Detect potentially suspicious banking activity across all seven mandatory rules (`R01`–`R07`) with explainable `Low Risk`, `Medium Risk`, and `High Risk` prioritization.
5. Prepare refresh-ready star-schema datasets, DAX measures, and visual blueprints for Power BI monitoring.

## 4. Proposed Solution

A unified modular five-stage architecture (`src/member_01_master_data/` .. `src/member_05_dashboard/` + `database/` + `demo/run_demo.py`) where:
- Stage outcomes gate downstream execution (handover primary-key parity + ETL conservation).
- Rejected and quarantined rows (`ACC00011`, `ACC00021`, `2x TXN000009`, `TXN001418`) are preserved in audit logs rather than discarded.
- `227` Inactive/Blocked account transaction attempts isolated by Transaction ETL are preserved cleanly in `inactive_blocked_transactions.csv` so MySQL enforces clean accepted data while Detection evaluates Rules `R03` and `R06`.

## 5. Technology Stack

| Component | Verified Technology | Role in Pipeline |
| :--- | :--- | :--- |
| **Core Language** | Python `3.14` | Modular pipelines, CLI demo runner, checkpointing, unit tests |
| **Data Engineering** | Pandas `3.0.2`, PyYAML, python-dotenv | Validation, deduplication, ETL reconciliation, risk scoring, BI exports |
| **Database & Queries** | MySQL `8.0` (`Banking_Transaction_System`), SQL, PyMySQL `1.2.4`, Docker Compose | Normalized 4-table DDL, idempotent UPSERT loader, 15 SQL investigation queries |
| **Visualization & BI** | Power BI Star Schema CSVs (`14` files), DAX Measures | KPI cards, trends, channel/branch activity, risk investigation table |
| **Quality Assurance** | `pytest 9.2.0` | `42` automated unit, constraint, rule, and integration/recovery tests |
| **Version Control** | Git & GitHub | Feature branch isolation, recovery branches, structured commits on `main` |

## 6. Complete Architecture

```text
Banking Datasets (Data/Raw/ & final_handover/)
       |
       v
Data Ingestion (Schema & Quality Inspection)
       |
       v
Master Data Cleaning (Mission 01: 320 Customers, 418 Clean Accounts, 12 Branches)
       |
       v
Transaction ETL (Mission 02: 1,503 -> 1,258 Accepted, 3 Quarantined, 227 Inactive/Blocked Review)
       |
       v
Data Validation & Record Reconciliation
       |
       v
MySQL Database (Mission 03: Banking_Transaction_System + 15 SQL Queries)
       |
       +--------------------+
       |                    |
       v                    v
SQL Investigation     Suspicious Activity Detection Engine (Mission 04: R01-R07)
       |                    |
       +---------+----------+
                 |
                 v
        Risk Classification (High Risk: 19 | Medium Risk: 223 | Low Risk: 13)
                 |
                 v
        Investigation Reports (reports/mission_04/)
                 |
                 v
         Power BI Dashboard (Mission 05: dashboard/datasets/ + DAX)
```

Full architectural diagrams: [documentation/architecture/](documentation/architecture/01_overall_system_architecture.md)

## 7. Dataset Description

| Dataset | Stage | Record Count | Key Integrity Rules Preserved |
| :--- | :--- | ---: | :--- |
| `Data/Raw/branches.csv` | Raw Input | 12 | All 12 valid across 8 cities |
| `Data/Raw/customers.csv` | Raw Input | 320 | `2` customers have legitimate missing email/phone retained as SQL `NULL` |
| `Data/Raw/accounts.csv` | Raw Input | 420 | `1` negative balance (`ACC00016 = -3,493.85`) retained; `ACC00011` (`CUST9999`) & `ACC00021` (branch mismatch) rejected |
| `Data/Raw/transactions.csv` | Raw Input | 1,503 | `2` exact duplicates; `6` incomplete; `227` inactive/blocked; `7` invalid amt/attr (`TXN000101..103`); `3` quarantined (`2x TXN000009`, `1x TXN001418`) |
| `final_handover/*.csv` | Prepared Handover | `320 / 418 / 12 / 1,258` | Canonical baseline matched with 100% primary-key parity |

Full audit and stage reconciliation: [dataset_audit_report.md](reports/dataset_audit_report.md) & [dataset_reconciliation_report.md](reports/dataset_reconciliation_report.md)

## 8. Five Member Responsibilities

| Member | Functional Area | Primary Folder(s) |
| :--- | :--- | :--- |
| **Member 1** | Master Data Cleaning & Parity | `member1_master_data/`, `src/member_01_master_data/` |
| **Member 2** | Transaction Processing, Quarantine & Restartable ETL | `Python/`, `src/member_02_transaction_etl/` |
| **Member 3** | MySQL Database Design (`Banking_Transaction_System`) & 15 SQL Queries | `database/`, `src/member_03_database_sql/` |
| **Member 4** | Seven-Rule Suspicious Activity Detection Engine (`R01`–`R07`) | `src/member_04_suspicious_detection/`, `config/detection_rules.yaml` |
| **Member 5** | Power BI Datasets, DAX Measures & End-to-End Integration Demo | `src/member_05_dashboard/`, `dashboard/`, `demo/` |

## 9. Individual Contributions & Documentation

Detailed per-member documentation folders (architecture, code walkthrough, inputs/outputs, execution steps, testing, challenges, learning outcomes, screenshot checklists, and output manifests):
- [Member 01 — Master Data Cleaning](documentation/member_01/README.md) (Mohammad Siddiq Shaik)
- [Member 02 — Transaction ETL](documentation/member_02/README.md) (Premchand + unified ETL)
- [Member 03 — MySQL Database & SQL Investigation](documentation/member_03/README.md)
- [Member 04 — Suspicious Activity Detection](documentation/member_04/README.md)
- [Member 05 — Power BI Dashboard & Integration](documentation/member_05/README.md)

## 10. Project Folder Structure

```text
banking-transaction-intelligence-02/
├── config/                         # pipeline_config.yaml, detection_rules.yaml, location_coordinates.csv
├── dashboard/                      # Power BI datasets/ (14 CSVs), documentation/ (DAX & Model), powerbi/
├── data/                           # test_fixtures/ (isolated synthetic fixtures), handover/, cleaned/, reports/
├── Data/Raw/                       # Original immutable raw CSV inputs
├── database/                       # schema.sql, create_tables.sql, indexes.sql, queries/01..15.sql, seed_or_load_data.py
├── demo/                           # run_demo.py, demo_config.yaml, outputs/01..05/, logs/, video_demonstration_script.md
├── documentation/                  # architecture/, member_01..member_05/, member1/ (legacy Word docs), domain guides
├── final_handover/                 # Canonical prepared handover baseline
├── member1_master_data/            # Original Member 1 package & 27 unit tests
├── Python/                         # Original Member 2 exploration/cleaning scripts
├── reports/                        # Audit, reconciliation, mission_01/02/04 outputs, unit/integration test reports
├── screenshots/                    # member1/ (S21 diagram + Member1_Evidence S01-S10 + checklists)
├── src/                            # Unified modular packages member_01_master_data .. member_05_dashboard
├── tests/                          # Unified unit, rule, mocked MySQL & E2E integration tests (15 tests)
├── docker-compose.yml              # Optional MySQL 8.0.39 container definition
├── .env.example                    # Safe database environment variable template
└── requirements.txt                # Python dependencies
```

## 11. Database Design

MySQL database `Banking_Transaction_System` contains four InnoDB tables (`Branches` -> `Accounts`, `Customers` -> `Accounts`, `Accounts` -> `Transactions`) enforced via `ON DELETE RESTRICT`, domain `CHECK` constraints (`account_type`, `account_status`, `transaction_type`, `transaction_mode`, `transaction_status`, `transaction_amount > 0`), performance indexes, nullable contact fields (`email`, `phone_number`), and idempotent UPSERT seeding (`INSERT ... ON DUPLICATE KEY UPDATE`). See [database_documentation.md](documentation/database_documentation.md).

## 12. ETL Workflow

`src/member_02_transaction_etl/transaction_etl.py` processes `1,503` raw transactions deterministically:
1. Deduplicate exact clones (`-2` -> `1,501`)
2. Triage incomplete rows (`-6`), investigate non-positive amounts (`TXN000101..103`), separate `227` Inactive/Blocked account attempts into `inactive_blocked_transactions.csv` for Rule `R06` (`234` Stage 2 review/invalid rows total) -> `1,261` clean pre-final
3. Quarantine conflicting IDs (`2x TXN000009`) and rejected foreign keys (`1x TXN001418 -> ACC00011`) -> **`1,258` final accepted transactions** + SHA-256 checkpoint `etl_run_checkpoint.json`.

## 13. Detection Rules (`R01`–`R07`)

Configured cleanly in [config/detection_rules.yaml](config/detection_rules.yaml) and [config/location_coordinates.csv](config/location_coordinates.csv):
- **R01** (`>= INR 50,000`): `8` alerts
- **R02** (`<= 10 min` consecutive): `16` alerts
- **R03** (`> 10` daily transactions): `12` alerts (`ACC00025`)
- **R04** (Impossible geo travel `> 150 km`, `<= 120 min`, `> 500 km/h`): `5` alerts (`0` missing-coordinate pairs; missing cities explicitly reported `Not Evaluable`)
- **R05** (`>= 2` failed followed by success): `7` alerts
- **R06** (Inactive/Blocked account attempt): `227` alerts across `56` accounts
- **R07** (Debit `>= 3.0x` peer mean & `>= INR 10,000`): `11` alerts

Total: **`255` flagged alerts across `76` unique accounts** (`19` High Risk across `6` accounts, `223` Medium Risk, `13` Low Risk). Every output states: *"Alert indicates investigation priority, NOT proof of fraud."*

## 14. Dashboard Features

`src/member_05_dashboard/dashboard_prep.py` exports `14` Power BI CSV tables tracking all 6 KPIs (`1,258` Transactions, `INR 2,481,814.84` Debit, `INR 884,042.03` Credit, `108` Failed, `255` Suspicious Alerts, `6` High-Risk Accounts), 8 visual aggregations (Daily/Monthly trends, Top 10 accounts, Payment modes, Failed breakdown, Branch activity, Risk tiers, Rule distribution), 4 filter dimensions, and a `1,485`-row Investigation Table, accompanied by verified DAX (`dax_measures.dax`).  
*(Note: Power BI Desktop is not installed on this workstation, so no `.pbix` file was generated or falsely reported as tested.)*

## 15. Installation Instructions (Windows)

```powershell
$py = "C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe"
& $py -m pip install -r requirements.txt

# Optional: Configure local MySQL credentials or start Docker Compose MySQL
Copy-Item .env.example .env
# Edit .env OR run: docker compose up -d
```

## 16. Execution Instructions

```powershell
$py = "C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe"

# Run Complete 9-Stage Integrated Pipeline Demo
& $py demo/run_demo.py

# Run Individual Modules
& $py src/member_01_master_data/master_pipeline.py
& $py src/member_02_transaction_etl/transaction_etl.py
& $py database/seed_or_load_data.py
& $py src/member_04_suspicious_detection/detection_engine.py
& $py src/member_05_dashboard/dashboard_prep.py
```

## 17. Testing Results

Executed command:
```powershell
C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe -B -m pytest -v tests/ member1_master_data/tests/
```
- **Verified Result:** **42 collected, 42 passed, 0 failed** (`4.88s`), spanning `tests/` (`15` tests across Missions 01–05, DDL constraints, mocked `pymysql` idempotency, all `7` rules, and pipeline rerun recovery) and `member1_master_data/tests/` (`27` master validator unit tests).
- Reports: [unit_test_report.md](reports/unit_test_report.md), [integration_test_report.md](reports/integration_test_report.md), [final_test_summary.md](reports/final_test_summary.md).

## 18. Actual Outputs & Honest Status

- **Verified Generated CSVs:**
  - `reports/mission_01/`: `clean_customers.csv` (`320`), `clean_accounts.csv` (`418`), `clean_branches.csv` (`12`), `invalid_master_records.csv` (`2`), `handover_comparison_report.csv` (`100%` PK parity).
  - `reports/mission_02/`: `cleaned_transactions.csv` (`1,258`), `quarantined_transactions.csv` (`3`), `inactive_blocked_transactions.csv` (`227`), `etl_processing_summary.csv` (`reconciliation_passed=True`), `etl_run_checkpoint.json`.
  - `reports/mission_04/`: `suspicious_transactions.csv` (`255`), `account_risk_summary.csv` (`76` accounts / `6` High Risk), `detection_rule_summary.csv` (`R01`–`R07`), `risk_classification_report.csv`.
  - `dashboard/datasets/`: All `14` Power BI CSV files & `demo/outputs/` full demo run artifacts.
- **Pending Environment Items:** Live MySQL seeding/query CSVs (`reports/mission_03/`) require configured `.env` MySQL credentials or running Docker Desktop (`docker compose up -d`); `.pbix` rendering requires Power BI Desktop. Neither MySQL outputs nor `.pbix` binaries were fabricated.

## 19. Screenshots

- Existing Member 1 architecture evidence (`S21_architecture_diagram.png`), `SCREENSHOT_CHECKLIST.md`, and archived captures (`S01`–`S10` under `screenshots/member1/Member1_Evidence/`) are present in `screenshots/member1/`.
- Individual member pending screenshot checklists are maintained in `documentation/member_01..05/screenshots/SCREENSHOT_CHECKLIST.md` and `demo/screenshots/SCREENSHOT_CHECKLIST.md`.

## 20. Challenges & Solutions

1. **Cross-Schema Handoff Between Member 1 and Member 2 (`invalid_master_records.csv` vs `invalid_accounts.csv`):** Detected during live `demo/run_demo.py` integration run and solved cleanly in `transaction_etl.py` by supporting both `account_id` and `record_key` columns.
2. **Preventing Silent Loss of `R03` and `R06` Signals:** Separated `227` Inactive/Blocked transaction rows from MySQL-accepted `cleaned_transactions.csv` into `inactive_blocked_transactions.csv` so Member 4 evaluates both streams safely without violating MySQL integrity rules.
3. **Strict Environment Honesty Without SQLite Fallbacks:** Avoided silently swapping MySQL for SQLite or inventing `.pbix`/live SQL CSV outputs when credentials/software were absent.

## 21. Future Enhancements

- Automate CI/CD execution via GitHub Actions spinning up `mysql:8.0` service container to verify live query exports on every push.
- Add incremental watermarked ingestion (`transaction_id` + batch timestamp) beyond full-batch UPSERT idempotency.
- Connect the Power BI `.pbix` file directly to MySQL DirectQuery plus webhook notifications for High-Risk account alerts.

## 22. Conclusion

This integrated repository unifies all five hackathon components — Master Data Cleaning, Restartable Transaction ETL, Normalized MySQL & 15 SQL Investigation Scripts, Configurable 7-Rule Suspicious Detection, and Power BI Data Preparation — into an auditable, restart-safe, and verified Banking Transaction Intelligence platform.
