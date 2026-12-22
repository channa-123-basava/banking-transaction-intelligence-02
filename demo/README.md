# End-to-End Pipeline Demonstration (`demo/`)

## Overview

This directory orchestrates the complete **Banking Transaction Intelligence and Data Engineering** workflow end-to-end across all functional stages, saving verified artifacts under `demo/outputs/`.

## Directory Structure

- `run_demo.py` — Main Windows-ready Python orchestration script covering all 9 stages (`Master Data Management`, `Transaction Processing and ETL`, `Banking Database Management`, `SQL Investigation and Analytics`, `Suspicious Activity Detection`, `Risk Analysis`, and `Interactive Dashboard and Reporting`).
- `demo_config.yaml` — Path and stage configuration.
- `data/sample/` — Notes and pointers to isolated synthetic edge-case fixtures (`data/test_fixtures/`).
- `outputs/01_master_data_cleaning/` — Master cleaning datasets, handover parity comparison, and stage inspection report.
- `outputs/02_transaction_etl/` — Cleaned accepted transactions (`1,258`), quarantined rows (`3`), invalid rows, and inactive/blocked review stream (`227`).
- `outputs/03_database/` — MySQL `Banking_Transaction_System` load verification (`12 / 320 / 418 / 1,258`) plus `15` SQL query CSVs.
- `outputs/04_suspicious_detection/` — Seven-rule suspicious transaction alerts (`255` distinct flagged tx / `286` individual rule triggers), risk classification (`Low`/`Medium`/`High`), and account risk summaries (`76` accounts).
- `outputs/05_dashboard/` — All `14` dashboard star-schema and pre-aggregated CSV datasets.
- `logs/` — Execution log (`demo_run.log`).
- `final_results/` — End-to-end execution report (`DEMO_EXECUTION_REPORT.md` & `demo_execution_summary.json`).
- `video_demonstration_script.md` — System walkthrough script with exact commands.

## How to Run on Windows

```powershell
$py = "C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe"

# Run full 9-stage pipeline demonstration
& $py demo/run_demo.py

# Launch interactive Streamlit web dashboard + Excel workbook generator
powershell -ExecutionPolicy Bypass -File dashboard/run_dashboard.ps1
```
