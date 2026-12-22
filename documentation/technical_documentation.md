# Technical Documentation — Banking Transaction Intelligence

This document maps the software architecture, module interfaces, and configuration design across all five project missions.

## 1. Codebase Architecture (`src/` & `database/`)

- `config/pipeline_config.yaml` — Canonical dataset paths and processing limits.
- `config/detection_rules.yaml` & `config/location_coordinates.csv` — Thresholds, rule weights, risk bands, and 8 verified Indian city lat/lon pairs.
- `member1_master_data/` & `src/member_01_master_data/master_pipeline.py` — Master data inspection, cleaning, FK integrity, and handover parity (`run_mission_01()`).
- `Python/` & `src/member_02_transaction_etl/transaction_etl.py` — Multi-stage transaction ETL (`run_mission_02()`), negative-amount classification, quarantine isolation, and SHA-256 checkpointing.
- `database/` (`schema.sql`, `create_tables.sql`, `indexes.sql`, `queries/01..15.sql`, `seed_or_load_data.py`) & `src/member_03_database_sql/mysql_pipeline.py` — Normalized MySQL DDL, idempotent loader (`run_mission_03()`), count verifier, and 15 SQL investigation scripts.
- `src/member_04_suspicious_detection/detection_engine.py` — Independent seven-rule anomaly detection & scoring (`detect_suspicious_transactions()`, `run_mission_04()`).
- `src/member_05_dashboard/dashboard_prep.py` — Star-schema & Power BI mart generator (`run_mission_05()`).
- `demo/run_demo.py` — Sequential 9-stage orchestrator.

## 2. Architecture & Domain Guides

- System & diagrams: [architecture/01_overall_system_architecture.md](architecture/01_overall_system_architecture.md) through [architecture/07_technology_stack.md](architecture/07_technology_stack.md)
- Complete report: [architecture/complete_project_report.md](architecture/complete_project_report.md)
- Database guide: [database_documentation.md](database_documentation.md)
- ETL guide: [etl_documentation.md](etl_documentation.md)
- Detection engine guide: [fraud_detection_documentation.md](fraud_detection_documentation.md)
- Dashboard guide: [../dashboard/documentation/powerbi_data_model.md](../dashboard/documentation/powerbi_data_model.md)
- Testing guide: [testing_documentation.md](testing_documentation.md)
