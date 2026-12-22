# Complete End-to-End Demonstration (`demo/`)

## Overview

This folder orchestrates all five team members' modules sequentially against the canonical hackathon banking datasets (`Data/Raw/` + `final_handover/`) and saves stage-by-stage artifacts under `demo/outputs/`.

## Directory Structure

- `run_demo.py` — Main Windows-ready Python orchestration script covering all 9 stages.
- `demo_config.yaml` — Path and stage configuration.
- `data/sample/` — Notes and pointers to isolated sample/test fixtures (`data/test_fixtures/`).
- `outputs/01_master_data_cleaning/` — Master cleaning datasets, handover parity comparison, and stage inspection report.
- `outputs/02_transaction_etl/` — Cleaned accepted transactions (`1,258`), quarantined rows (`3`), invalid rows, and inactive/blocked review stream (`227`).
- `outputs/03_database/` — MySQL load & verification status plus 15 SQL query CSVs (when MySQL credentials are configured).
- `outputs/04_suspicious_detection/` — Seven-rule suspicious transaction alerts (`255`), risk classification (`Low`/`Medium`/`High`), and account risk summaries.
- `outputs/05_dashboard/` — All `14` Power BI-ready star schema and pre-aggregated CSV datasets.
- `logs/` — Execution log (`demo_run.log`).
- `final_results/` — End-to-end execution report (`DEMO_EXECUTION_REPORT.md` & `demo_execution_summary.json`).
- `video_demonstration_script.md` — Scene-by-scene 11-part hackathon presentation script with exact commands.

## How to Run on Windows

```powershell
# Recommended (gracefully logs MySQL status if local MySQL credentials are not yet configured)
C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe demo/run_demo.py

# Strict MySQL enforcement mode (after configuring .env or starting docker compose up -d)
C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe demo/run_demo.py --require-mysql
```
