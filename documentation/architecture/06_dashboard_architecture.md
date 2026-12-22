# Dashboard & BI Reporting Architecture

## 1. Reporting Layer Design (`src/member_05_dashboard/dashboard_prep.py`)

```mermaid
flowchart LR
    M1["Mission 01 Outputs (Customers 320, Accounts 418, Branches 12)"] --> PREP["dashboard_prep.py"]
    M2["Mission 02 Accepted & Review Transactions (1,258 + 227)"] --> PREP
    M4["Mission 04 Detection Alerts (255 Flagged / 76 Accounts)"] --> PREP
    PREP --> STAR["Star Schema CSVs (dim_customers, dim_accounts, dim_branches, fact_transactions)"]
    PREP --> MART["Investigation Mart (transaction_investigation_table: 1,485 rows)"]
    PREP --> AGG["8 Pre-Aggregated Visual CSVs + kpi_summary.csv"]
    STAR & MART & AGG --> PBI_SPEC["Power BI DAX Measures + Data Model + Layout Guide"]
```

## 2. Dashboard Modules & Traceability

- **KPI Layer (`kpi_summary.csv` & `dax_measures.dax`):**
  - Total Transaction Count: `1,258`
  - Total Debit Amount: `INR 2,481,814.84`
  - Total Credit Amount: `INR 884,042.03`
  - Failed Transactions: `108`
  - Suspicious Transactions: `255` (`28` accepted stream + `227` inactive/blocked review stream)
  - High-Risk Accounts: `6`
- **Analytical Chart Marts (`dashboard/datasets/`):**
  - Daily Trends (`82` dates), Monthly Trends (`3` months), Top 10 Active Accounts (`ACC00066` #1 at `11` transactions), Transaction Mode Analysis (`5` modes), Failed Transaction Analysis (`102` grouped rows), Branch-Wise Activity (`12` branches), Risk Category Distribution (`3` levels), Suspicious Rule Distribution (`R01`–`R07`), and `transaction_investigation_table.csv` (`1,485` rows).
- **Power BI Desktop Status:** Power BI Desktop is not installed in the build environment, so no `.pbix` binary was generated or falsely claimed as tested; full import steps live in [dashboard/powerbi/README.md](../../dashboard/powerbi/README.md).
