# System Demonstration Script (Banking Transaction Intelligence)

**Flow:** Complete functional walkthrough showcasing the integrated system from raw ingestion through SQL analytics, seven-rule suspicious activity detection, risk scoring, interactive Streamlit analytics, and Excel reporting.

---

## Scene 1 — Project Overview (0:00 – 0:45)
- **Visual to Display:** Root [README.md](../README.md) & repository layout.
- **Narration:** Introduce *Banking Transaction Intelligence and Data Engineering* — an end-to-end Python, Pandas, MySQL, SQL, Streamlit, Plotly, and Excel analytics platform converting raw banking exports into verified ledger persistence, anomaly alerts, and interactive visualizations.

## Scene 2 — Problem Statement & Data Quality Risks (0:45 – 1:30)
- **Visual to Display:** [reports/dataset_audit_report.md](../reports/dataset_audit_report.md) and [reports/dataset_reconciliation_report.md](../reports/dataset_reconciliation_report.md).
- **Narration:** Highlight concrete raw data issues: conflicting duplicate transaction amounts (`TXN000009`), broken foreign keys (`ACC00011`, `TXN001418`), branch mismatch (`ACC00021`), preserved overdraft (`ACC00016`), legitimate nullable customer contact fields (`2` customers), and inactive/blocked transaction attempts (`227` rows).

## Scene 3 — Dataset Overview (1:30 – 2:15)
- **Command to Run:**
  ```powershell
  $py = "C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe"
  & $py -c "import pandas as pd; [print(f, len(pd.read_csv(f'Data/Raw/{f}'))) for f in ['branches.csv','customers.csv','accounts.csv','transactions.csv']]"
  ```
- **Narration:** Verify raw volumes (`12` branches, `320` customers, `420` accounts, `1,503` transactions) and canonical handover targets (`320`, `418`, `12`, `1,258`, `2` invalid accounts, `3` quarantined transactions).

## Scene 4 — System Architecture (2:15 – 3:00)
- **Visual to Display:** [documentation/architecture/01_overall_system_architecture.md](../documentation/architecture/01_overall_system_architecture.md) and [Member_3_Database_Engineering/ER_Diagram/ER.png](../Member_3_Database_Engineering/ER_Diagram/ER.png).
- **Narration:** Walk top-to-bottom across Master Data Management -> Transaction Processing & ETL -> Banking Database Management & SQL Investigation -> Suspicious Activity Detection -> Risk Analysis -> Interactive Dashboard and Excel Reporting.

## Scene 5 — Master Data Management (3:00 – 4:00)
- **Command to Run:**
  ```powershell
  & $py src/member_01_master_data/master_pipeline.py
  ```
- **Narration:** Demonstrate `12` clean branches, `320` clean customers (`2` NULL contact fields retained), `418` clean accounts (`ACC00016` overdraft retained), `2` isolated invalid accounts (`ACC00011`, `ACC00021`), and `100%` primary-key parity with `output/final_handover/`.

## Scene 6 — Transaction Processing and ETL (4:00 – 5:00)
- **Command to Run:**
  ```powershell
  & $py src/member_02_transaction_etl/transaction_etl.py
  ```
- **Narration:** Walk through exact deduplication (`1,503 -> 1,501`), incomplete/invalid triage (`6` incomplete, `7` amount/attribute failures), isolation of `227` inactive/blocked attempts for Rule `R06`, quarantine of `3` disputed/invalid FK records (`2x TXN000009` + `1x TXN001418`), and **`1,258` MySQL-ready transactions** with SHA-256 checkpointing.

## Scene 7 — Banking Database Management & SQL Investigation (5:00 – 6:00)
- **Commands to Run:**
  ```powershell
  & $py database/seed_or_load_data.py
  Get-Content reports/mission_03/database_verification_report.csv
  Get-ChildItem reports/mission_03/*.csv | Select-Object Name
  ```
- **Narration:** Show `Banking_Transaction_System` verification (`Branches=12`, `Customers=320`, `Accounts=418`, `Transactions=1,258`) and all `15` SQL analytical query exports.

## Scene 8 — Suspicious Activity Detection & Risk Analysis (6:00 – 7:15)
- **Command to Run:**
  ```powershell
  & $py src/member_04_suspicious_detection/detection_engine.py
  ```
- **Narration:** Review all `7` detection rules (`R01`–`R07` producing `286` individual rule alerts across `255` distinct flagged transactions and `76` accounts; `6` High Risk accounts led by `ACC00025`) and highlight the compliance policy: *alerts trigger analyst investigation, not proof of fraud.*

## Scene 9 — Interactive Dashboard & Excel Reporting (7:15 – 8:30)
- **Command to Run:**
  ```powershell
  powershell -ExecutionPolicy Bypass -File dashboard/run_dashboard.ps1
  ```
- **Visual to Display:** Live browser view (`http://localhost:8501`) across all 5 tabs (`Executive Overview`, `Transaction Analytics`, `Suspicious Activity Monitoring`, `Risk Analysis`, `Customer & Branch Analytics`), filters, and generated workbook `dashboard/Banking_Transaction_Intelligence_Dashboard.xlsx` (`8` sheets).

## Scene 10 — End-to-End Orchestration & Automated Testing (8:30 – 9:30)
- **Commands to Run:**
  ```powershell
  & $py demo/run_demo.py
  & $py -m pytest -v tests/ member1_master_data/tests/ risk_analytics/tests/
  ```
- **Narration:** Highlight full 9-stage pipeline automation and `57/57` automated tests passing across master validation, ETL reconciliation, MySQL DDL/loader checks, seven-rule detection, risk analytics, Excel generation, and Streamlit `AppTest`.
