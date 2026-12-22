# Power BI Dashboard Package (`dashboard/powerbi/`)

## Environment Verification & Honest Status

- **Power BI Desktop Status:** Not installed on the build workstation (`PBIDesktop.exe` not present).
- **Policy Compliance:** No `.pbix` binary file was fabricated or claimed as tested in Power BI Desktop.
- **What Is Delivered:** A complete, refresh-ready set of 13 dimensional and pre-aggregated CSV datasets in `dashboard/datasets/`, a star-schema data model specification, verified DAX measures, and a complete visual layout guide in `dashboard/documentation/`.

## Datasets Prepared by `src/member_05_dashboard/dashboard_prep.py`

| Dataset File | Row Count | Purpose in Power BI Model |
| :--- | ---: | :--- |
| `fact_transactions.csv` | 1,258 | Core accepted transactions fact table |
| `dim_customers.csv` | 320 | Customer dimension (`customer_id` PK) |
| `dim_accounts.csv` | 418 | Account dimension (`account_id` PK) |
| `dim_branches.csv` | 12 | Branch dimension (`branch_id` PK, `branch_name` lookup) |
| `transaction_investigation_table.csv` | 1,485 | Combined investigation mart (`FINAL_ACCEPTED` + `ETL_INACTIVE_BLOCKED_REVIEW`) |
| `kpi_summary.csv` | 9 | Verified pipeline KPI reconciliation benchmarks |
| `daily_transaction_trends.csv` | 82 | Pre-aggregated daily trend series |
| `monthly_transaction_trends.csv` | 3 | Pre-aggregated monthly trend series (Oct–Dec 2026) |
| `top_10_active_accounts.csv` | 10 | Top 10 accounts ranked by accepted transaction count |
| `transaction_mode_analysis.csv` | 5 | Activity and failure counts across `upi`, `imps`, `card`, `neft`, `atm` |
| `failed_transaction_analysis.csv` | 102 | Failed transaction breakdown by account, branch, and mode |
| `branch_wise_activity.csv` | 12 | Branch-level accepted volume and failed count |
| `risk_category_distribution.csv` | 3 | High (`19`), Medium (`223`), and Low (`13`) risk alert breakdown |
| `suspicious_rule_distribution.csv` | 7 | Trigger counts across rules `R01`–`R07` |

*(Total CSV files in `dashboard/datasets/`: 14)*

## Steps to Build the `.pbix` Report in Power BI Desktop

1. First refresh upstream outputs if new data arrives:
   ```powershell
   C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe src/member_05_dashboard/dashboard_prep.py
   ```
2. Open **Power BI Desktop** -> **Get data** -> **Text/CSV** and import the tables listed above from `dashboard/datasets/`.
3. Configure relationships according to [powerbi_data_model.md](../documentation/powerbi_data_model.md).
4. Create a `Dim_Date` table using the DAX template in [dax_measures.dax](../documentation/dax_measures.dax) and mark it as the Date table.
5. Paste the DAX measures from [dax_measures.dax](../documentation/dax_measures.dax) into a dedicated `_Measures` table.
6. Assemble the report pages, KPI cards, slicers, 8 required visuals, and investigation drill-through table following [dashboard_layout_guide.md](../documentation/dashboard_layout_guide.md).
7. Save the finished file as `dashboard/powerbi/banking_transaction_intelligence.pbix`.
