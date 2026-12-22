# Technology Stack Architecture

## 1. Verified Technologies Actually Used in This Repository

```mermaid
flowchart TD
    subgraph DATA_ENG["Data Engineering & ETL (Missions 01, 02, 04, 05)"]
        PY["Python 3.14"]
        PD["Pandas 3.0.2"]
        YAML["PyYAML & python-dotenv"]
        TEST["pytest 9.2.0"]
    end

    subgraph STORAGE["Relational Persistence & Investigation (Mission 03)"]
        MYSQL["MySQL 8.0+ (Banking_Transaction_System)"]
        PYMYSQL["PyMySQL 1.2.4 Client"]
        SQL["15 Analytical SQL Scripts + Schema DDL"]
        DOCKER["Docker Compose (mysql:8.0.39 container option)"]
    end

    subgraph BI_DOC["Analytics, Visualization & Collaboration"]
        PBI["Power BI Desktop Data Model & DAX (14 Ready CSV Marts)"]
        DOCX["python-docx 1.2.0 / Markdown / Mermaid"]
        GIT["Git & GitHub (Feature Branches -> Recovery -> main)"]
    end

    DATA_ENG --> STORAGE --> BI_DOC
```

## 2. Technology Inventory & Purpose Matrix

| Technology | Version / Scope Observed | Primary Role in System |
| :--- | :--- | :--- |
| **Python** | `3.14` (`C:\Users\khamu\...\Python314\python.exe`) | Core execution language for ETL, detection, loader, demo runner, and tests |
| **Pandas** | `3.0.2` | Vectorized data validation, cleaning, reconciliation, rule evaluation, and BI aggregation |
| **PyYAML & python-dotenv** | Configured in `requirements.txt` | Externalized thresholds (`config/*.yaml`) and safe MySQL credential loading (`.env`) |
| **MySQL 8.0 & PyMySQL** | `mysql.exe 8.0.39` / `pymysql 1.2.4` / `docker-compose.yml` | Normalized transactional database (`Branches`, `Customers`, `Accounts`, `Transactions`) and 15 investigation queries |
| **Power BI (CSV + DAX + Model Spec)** | 14 exported CSV datasets + `dax_measures.dax` | Executive KPIs, branch/channel performance, risk scoring, and investigation drill-down |
| **pytest** | `9.2.0` | Automated unit, edge-case, rule isolation, MySQL mock, and integration pipeline verification |
| **Git & GitHub** | Local + `origin` | Version control across member feature branches and safe integration onto `main` |
