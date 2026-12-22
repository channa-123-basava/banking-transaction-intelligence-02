# Hackathon Video Demonstration Script (Banking Transaction Intelligence)

**Presenter Flow:** End-to-end walkthrough showcasing all five team members' modules working together on the canonical HCL Day 02 hackathon datasets (`1,503` raw transactions -> `1,258` accepted -> `255` flagged alerts).

---

## Scene 1 — Project Introduction (0:00 – 0:45)
- **Visual to Display:** Root repository `README.md` & repository tree in VS Code / Explorer.
- **Narration:** Introduce the HCL Real-Time Model Hackathon Day 02 project — *Banking Transaction Intelligence and Suspicious Activity Investigation System* — explaining how five modules transform raw banking CSVs into an auditable MySQL database, SQL investigation suite, 7-rule alert engine, and Power BI monitoring layer.

## Scene 2 — Problem Statement & Data Quality Risks (0:45 – 1:30)
- **Visual to Display:** `reports/dataset_audit_report.md` and `reports/dataset_reconciliation_report.md`.
- **Narration:** Highlight real banking pitfalls found during audit: duplicate transactions (`TXN000009` with conflicting `2950.0` vs `4500.0`), broken foreign keys (`ACC00011 -> CUST9999`, `TXN001418 -> ACC00011`), branch mismatches (`ACC00021`), legitimate overdrafts (`ACC00016` negative balance), legitimate NULL contact fields, and transactions attempted on `Inactive`/`Blocked` accounts.

## Scene 3 — Dataset Overview (1:30 – 2:15)
- **Command to Run:**
  ```powershell
  $py = "C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe"
  & $py -c "import pandas as pd; [print(f, len(pd.read_csv(f'Data/Raw/{f}'))) for f in ['branches.csv','customers.csv','accounts.csv','transactions.csv']]"
  ```
- **Visual to Display:** Terminal output + `final_handover/README.txt`.
- **Narration:** Confirm `12` branches, `320` customers, `420` accounts, and `1,503` raw transactions, alongside the canonical handover outputs (`320`, `418`, `12`, `1,258`, `2` invalid accounts, `3` quarantined transactions).

## Scene 4 — Complete Project Architecture (2:15 – 3:00)
- **Visual to Display:** `documentation/architecture/01_overall_system_architecture.md` and `screenshots/member1/S21_architecture_diagram.png`.
- **Narration:** Walk top-to-bottom from Data Ingestion -> Master Cleaning -> Transaction ETL -> Validation -> MySQL Database -> SQL Investigation & Detection Engine -> Risk Classification -> Power BI Dashboard.

## Scene 5 — Member 1 Implementation & Output (Master Data Cleaning) (3:00 – 4:15)
- **Commands to Run:**
  ```powershell
  & $py src/member_01_master_data/master_pipeline.py
  ```
- **Visual to Display:** `demo/outputs/01_master_data_cleaning/handover_comparison_report.csv`, `invalid_master_records.csv`, and redacted evidence in `screenshots/member1/redacted/`.
- **Narration:** Show Member 1 (Mohammad Siddiq Shaik) outputs: `12` clean branches, `320` clean customers (`2` retained NULL emails/phones), `418` clean accounts (`ACC00016` overdraft retained), `2` invalid accounts separated cleanly (`ACC00011`, `ACC00021`), matching `final_handover/` with 100% PK parity.

## Scene 6 — Member 2 Implementation & Output (Transaction ETL) (4:15 – 5:30)
- **Command to Run:**
  ```powershell
  & $py src/member_02_transaction_etl/transaction_etl.py
  ```
- **Visual to Display:** `reports/mission_02/etl_processing_summary.csv`, `quarantined_transactions.csv`, and `inactive_blocked_transactions.csv`.
- **Narration:** Show Member 2 (Premchand's canonical rules reproduced in `transaction_etl.py`): `1,503` -> `-2` exact duplicates (`1,501`) -> `-6` incomplete -> `-227` inactive/blocked transactions held for Rule `R06` + `7` attribute errors -> `-3` quarantined (`2x TXN000009` + `1x TXN001418`) -> **1,258 MySQL-ready transactions**. Emphasize checkpoint restartability (`etl_run_checkpoint.json`).

## Scene 7 — Member 3 Database & SQL Investigation (5:30 – 6:45)
- **Commands to Run:**
  ```powershell
  Get-Content database/create_tables.sql -TotalCount 65
  Get-ChildItem database/queries/*.sql | Select-Object Name
  # When MySQL credentials (.env) or Docker Compose MySQL are active:
  & $py database/seed_or_load_data.py
  ```
- **Visual to Display:** `database/create_tables.sql`, `documentation/architecture/03_database_er_diagram.md`, and `database/queries/` (`01` through `15`). *(If MySQL `.env` is configured on presenter's machine, display loaded row counts `320 / 418 / 12 / 1,258` and SQL result CSVs in `reports/mission_03/`.)*

## Scene 8 — Member 4 Seven Detection Rules & Risk Alerts (6:45 – 8:00)
- **Command to Run:**
  ```powershell
  & $py src/member_04_suspicious_detection/detection_engine.py
  ```
- **Visual to Display:** `reports/mission_04/detection_rule_summary.csv`, `risk_classification_report.csv`, and `account_risk_summary.csv`.
- **Narration:** Demonstrate all 7 rules firing transparently: `R01` (`8`), `R02` (`16`), `R03` (`12` on `ACC00025`), `R04` (`5` geographical anomalies), `R05` (`7` failed-then-success), `R06` (`227` inactive/blocked attempts across `56` accounts), `R07` (`11` debit spikes). Highlight top compound case `ACC00025` (Score `100`, `High Risk`), and remind evaluators alerts trigger *investigation*, not automatic fraud accusation.

## Scene 9 — Member 5 Dashboard Demonstration (8:00 – 9:00)
- **Command to Run:**
  ```powershell
  & $py src/member_05_dashboard/dashboard_prep.py
  Get-Content dashboard/datasets/kpi_summary.csv
  ```
- **Visual to Display:** `dashboard/datasets/` CSV marts (`top_10_active_accounts.csv`, `transaction_mode_analysis.csv`, `branch_wise_activity.csv`), `dashboard/documentation/dax_measures.dax`, and `dashboard/documentation/dashboard_layout_guide.md` (or open `.pbix` if presenter imports CSVs into Power BI Desktop).

## Scene 10 — End-to-End Execution Using `run_demo.py` & Tests (9:00 – 10:00)
- **Commands to Run:**
  ```powershell
  & $py demo/run_demo.py
  & $py -m pytest -v tests/ member1_master_data/tests/
  ```
- **Visual to Display:** Live terminal progression (`Stage 1/9` -> `Stage 9/9`), `demo/final_results/DEMO_EXECUTION_REPORT.md`, `demo/logs/demo_run.log`, and `pytest` output.

## Scene 11 — Final Results & Conclusion (10:00 – 10:30)
- **Visual to Display:** `documentation/architecture/complete_project_report.md` and `reports/final_test_summary.md`.
- **Narration:** Summarize key achievements: full record conservation (`1,503` -> `1,258`), 7-rule multi-stream anomaly detection (`255` alerts / `6` high-risk accounts), zero silent data loss, and complete modular handoffs across all 5 members.
