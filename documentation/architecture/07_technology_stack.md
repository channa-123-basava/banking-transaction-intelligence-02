# Technology Stack Architecture

## 1. Verified Technologies Used Across Modules

```mermaid
flowchart TD
    subgraph DATA_ENG["Master Data Management, ETL & Detection"]
        PY["Python 3.14"]
        PD["Pandas 3.0.2"]
        YAML["PyYAML & python-dotenv"]
        TEST["pytest 9.2.0"]
    end

    subgraph STORAGE["Banking Database Management & SQL Investigation"]
        MYSQL["MySQL 8.0 (Banking_Transaction_System)"]
        PYMYSQL["PyMySQL 1.2.4 Client"]
        SQL["Schema DDL + 15 SQL Investigation Scripts"]
        DOCKER["Docker Compose (mysql:8.0)"]
    end

    subgraph BI_DOC["Interactive Dashboard, Excel Reporting & Docs"]
        ST["Streamlit 1.69.0 & Plotly 7.2.0"]
        XLS["XlsxWriter 3.3.7 & OpenPyXL 3.1.5"]
        PBI["14 BI Star-Schema CSV Marts & DAX"]
        GIT["Git & GitHub"]
    end

    DATA_ENG --> STORAGE --> BI_DOC
```

## 2. Technology Inventory & Purpose Matrix

| Technology | Version / Scope Verified | Primary Role in System |
| :--- | :--- | :--- |
| **Python** | `3.14.2` | Core execution runtime for data pipelines, detection engine, web dashboard, Excel generator, and tests |
| **Pandas** | `3.0.2` | Vectorized validation, deduplication, ETL reconciliation, risk aggregation, and BI transformations |
| **MySQL & PyMySQL** | MySQL `8.0` / `pymysql 1.2.4` / `docker-compose.yml` | Normalized relational database (`Banking_Transaction_System`) and `15` SQL investigation scripts |
| **Streamlit & Plotly** | `streamlit 1.69.0`, `plotly 7.2.0` | Automated 5-tab interactive analytics web dashboard with global filters and CSV downloads |
| **XlsxWriter & OpenPyXL** | `xlsxwriter 3.3.7`, `openpyxl 3.1.5` | Programmatic 8-worksheet formatted Excel workbook with KPI cards, charts, and AutoFilters |
| **PyYAML & python-dotenv** | Configured in `requirements.txt` | Externalized thresholds (`config/*.yaml`) and environment-based database credentials |
| **pytest** | `9.2.0` | `57` automated unit, rule, SQL/database, integration, and dashboard verification tests |
| **Git & GitHub** | Local + `origin` | Version control across integrated release branches |
