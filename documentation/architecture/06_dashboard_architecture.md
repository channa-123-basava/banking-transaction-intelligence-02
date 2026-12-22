# Interactive Dashboard & BI Reporting Architecture

## 1. Reporting Layer Design

```mermaid
flowchart LR
    MDM["Master Data Management (320 Customers, 418 Accounts, 12 Branches)"] --> PREP["Dashboard Data Preparation"]
    ETL["Transaction ETL (1,258 Accepted + 227 Inactive/Blocked Review)"] --> PREP
    SAD["Suspicious Detection & Risk Analysis (255 Flagged / 76 Accounts)"] --> PREP
    PREP --> STAR["14 CSV Marts (dashboard/datasets/)"]
    STAR --> ST_APP["Interactive Web Dashboard (Streamlit + Plotly: 5 Sections)"]
    STAR --> XL_GEN["Excel Dashboard Generator (XlsxWriter: 8 Worksheets)"]
    STAR --> PBI_SPEC["Power BI DAX Measures & Model Spec"]
```

## 2. Dashboard Modules & Traceability

- **Automated Streamlit Web App (`dashboard/app.py`):** Five tabs (`Executive Overview`, `Transaction Analytics`, `Suspicious Activity Monitoring`, `Risk Analysis`, `Customer & Branch Analytics`), global sidebar filters, automated cross-dataset consistency checks, and CSV/Excel exports.
- **Automated Excel Workbook (`dashboard/Banking_Transaction_Intelligence_Dashboard.xlsx`):** Eight formatted sheets (`Executive Dashboard`, `Transaction Analysis`, `Suspicious Activities`, `Risk Analysis`, `Customer Analysis`, `Branch Analysis`, `Data Quality`, `Raw Data`) with KPI cards, charts, conditional formatting, and AutoFilters.
- **KPI Baseline (`kpi_summary.csv` & Loader Validation):**
  - Accepted Transactions (`FINAL_ACCEPTED`): `1,258` (`+227 ETL_INACTIVE_BLOCKED_REVIEW`)
  - Accepted Debit Amount: `INR 2,481,814.84`
  - Accepted Credit Amount: `INR 884,042.03`
  - Failed Transactions: `108`
  - Distinct Suspicious Transactions: `255` (`286` individual `R01`–`R07` rule triggers)
  - High-Risk Accounts: `6` (across `76` unique flagged accounts)
