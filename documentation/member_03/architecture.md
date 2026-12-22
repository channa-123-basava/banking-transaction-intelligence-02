# Member 03 Individual Architecture

```mermaid
flowchart TD
    IN_M1["Member 1 Clean Master CSVs (12 Branches, 320 Customers, 418 Accounts)"] --> LOADER["database/seed_or_load_data.py -> run_mission_03()"]
    IN_M2["Member 2 Cleaned Transactions (1,258 Accepted Only)"] --> LOADER
    ENV[".env / MySQLConfig.from_env()"] --> LOADER

    LOADER --> DDL["schema.sql + create_tables.sql + indexes.sql"]
    DDL --> DB["MySQL: Banking_Transaction_System"]
    LOADER -->|"INSERT ... ON DUPLICATE KEY UPDATE (SQL NULL Kept)"| DB

    DB --> RECON["Source vs Table COUNT(*) Verification -> database_verification_report.csv"]
    DB --> Q15["15 SQL Investigation Scripts (database/queries/01..15.sql)"]
    Q15 --> OUT_M3["reports/mission_03/queries/*.csv -> Downstream Reporting"]
```
