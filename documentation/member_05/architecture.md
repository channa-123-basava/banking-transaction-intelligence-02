# Member 05 Individual Architecture

```mermaid
flowchart TD
    M1["Mission 01: Clean Customers (320), Accounts (418), Branches (12)"] --> PREP["src/member_05_dashboard/dashboard_prep.py"]
    M2["Mission 02: Cleaned Transactions (1,258) + Inactive/Blocked Review (227)"] --> PREP
    M4["Mission 04: Suspicious Alerts (255), Account Risk (76), Rule Summary (7)"] --> PREP

    PREP --> DS1["Star Schema Tables (dim_* & fact_transactions)"]
    PREP --> DS2["8 Pre-Aggregated Visual CSVs + kpi_summary.csv"]
    PREP --> DS3["transaction_investigation_table.csv (1,485 rows)"]

    DS1 & DS2 & DS3 --> PBI["Power BI Model, DAX Measures & Layout Guide (dashboard/documentation/)"]
```
