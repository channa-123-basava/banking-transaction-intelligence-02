# Member 05 Input & Output Explanation

## 1. Upstream Inputs

- Master tables (`320` customers, `418` accounts, `12` branches) from Member 1.
- Cleaned accepted transactions (`1,258`) + inactive/blocked stream (`227`) from Member 2.
- Suspicious detection CSVs (`255` flagged alerts across `76` accounts, `R01`–`R07` summary) from Member 4.

## 2. Prepared Dashboard Datasets (`dashboard/datasets/` & `demo/outputs/05_dashboard/`)

| Dataset File | Row Count | Visual / Model Role |
| :--- | ---: | :--- |
| `kpi_summary.csv` | 9 | Executive KPI card reconciliation metrics |
| `dim_customers.csv` | 320 | Customer dimension |
| `dim_accounts.csv` | 418 | Account dimension |
| `dim_branches.csv` | 12 | Branch dimension |
| `fact_transactions.csv` | 1,258 | Fact ledger table |
| `transaction_investigation_table.csv` | 1,485 | Analyst investigation drill-down table |
| `daily_transaction_trends.csv` | 82 | Daily trend chart |
| `monthly_transaction_trends.csv` | 3 | Monthly trend chart |
| `top_10_active_accounts.csv` | 10 | Top 10 active accounts bar chart |
| `transaction_mode_analysis.csv` | 5 | Channel mix (`upi`, `imps`, `card`, `neft`, `atm`) |
| `failed_transaction_analysis.csv` | 102 | Failure diagnostic breakdown |
| `branch_wise_activity.csv` | 12 | Branch-level activity bar chart |
| `risk_category_distribution.csv` | 3 | High / Medium / Low risk donut chart |
| `suspicious_rule_distribution.csv` | 7 | `R01`–`R07` distribution chart |
