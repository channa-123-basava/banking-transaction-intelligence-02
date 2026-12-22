# End-to-End Demo Screenshot Checklist

Capture actual execution screenshots into this folder before hackathon video submission:

1. `demo_01_dataset_inspection.png` — Terminal showing Stage 1/9 dataset counts (`Data/Raw/` and `final_handover/`).
2. `demo_02_master_and_etl.png` — Terminal showing Stage 2–3 handover parity PASSED and ETL reconciliation PASSED (`1,503 -> 1,258`).
3. `demo_03_mysql_load_and_queries.png` — MySQL `Banking_Transaction_System` row counts (`320 / 418 / 12 / 1,258`) and Stage 4–5 execution (once `.env` or Docker MySQL is started).
4. `demo_04_detection_rules.png` — Terminal / CSV view of all 7 detection rules (`R01`-`R07`) and High/Medium/Low risk counts.
5. `demo_05_dashboard_marts.png` — Power BI Desktop (or CSV Explorer) showing KPIs (`1,258` transactions, `255` alerts, `6` high-risk accounts).
6. `demo_06_full_pipeline_summary.png` — Complete `python demo/run_demo.py` Stage 1–9 run and `DEMO_EXECUTION_REPORT.md`.
