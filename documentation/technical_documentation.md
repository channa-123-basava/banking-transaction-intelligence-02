# Technical Documentation — Banking Transaction Intelligence

This guide describes the modular codebase layout and functional data flow across the **Banking Transaction Intelligence and Data Engineering** platform.

## 1. Functional Modules & Source Mapping

- **Master Data Management:** `src/member_01_master_data/master_pipeline.py` & `member1_master_data/` (`run_mission_01()` — schema inspection, customer/account/branch validation, FK enforcement, and handover parity).
- **Transaction Processing and ETL:** `src/member_02_transaction_etl/transaction_etl.py` & `Python/` (`run_mission_02()` — deduplication, negative-amount classification, quarantine isolation, and SHA-256 checkpointing).
- **Banking Database Management & SQL Investigation:** `database/` (`schema.sql`, `create_tables.sql`, `indexes.sql`, `queries/01..15.sql`, `seed_or_load_data.py`), `src/member_03_database_sql/mysql_pipeline.py` (`run_mission_03()`), and `Member_3_Database_Engineering/` (`Banking_Transaction_System` DDL, `ON DUPLICATE KEY UPDATE` load verification, `15` analytical queries).
- **Suspicious Activity Detection & Risk Analysis:** `src/member_04_suspicious_detection/detection_engine.py` (`detect_suspicious_transactions()`, `run_mission_04()`), `config/detection_rules.yaml`, `config/location_coordinates.csv`, and `risk_analytics/`.
- **Interactive Dashboard and Reporting:** `dashboard/` (`app.py`, `components/`, `utils/`, `excel_generator.py`, `run_dashboard.ps1`, `datasets/*.csv`) & `src/member_05_dashboard/dashboard_prep.py` (`run_mission_05()`).
- **End-to-End Pipeline Orchestrator:** `demo/run_demo.py` & `demo/demo_config.yaml`.

## 2. Detailed Technical Guides

- System & diagrams: [architecture/01_overall_system_architecture.md](architecture/01_overall_system_architecture.md) through [architecture/07_technology_stack.md](architecture/07_technology_stack.md)
- Complete report: [architecture/complete_project_report.md](architecture/complete_project_report.md)
- Database guide: [database_documentation.md](database_documentation.md)
- ETL guide: [etl_documentation.md](etl_documentation.md)
- Detection guide: [fraud_detection_documentation.md](fraud_detection_documentation.md)
- Dashboard guide: [../dashboard/DASHBOARD_GUIDE.md](../dashboard/DASHBOARD_GUIDE.md)
- Testing guide: [testing_documentation.md](testing_documentation.md)
