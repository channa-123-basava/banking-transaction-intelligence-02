# Member 01 Input & Output Explanation

## 1. Inputs Consumed (Read-Only from `Data/Raw/`)

| File | Records | Columns |
| :--- | ---: | :--- |
| `branches.csv` | 12 | `branch_id`, `branch_name`, `city`, `state`, `branch_manager` |
| `customers.csv` | 320 | `customer_id`, `customer_name`, `email`, `phone_number`, `city`, `state`, `registration_date` |
| `accounts.csv` | 420 | `account_id`, `customer_id`, `account_type`, `branch_name`, `account_open_date`, `account_status`, `available_balance` |

*(Plus optional read-only parity baseline in `final_handover/`.)*

## 2. Outputs Generated (`reports/mission_01/` & `demo/outputs/01_master_data_cleaning/`)

| Output File | Records | Description & Next-Member Usage |
| :--- | ---: | :--- |
| `clean_branches.csv` | 12 | Validated unique branches -> loaded to MySQL `Branches` & Power BI `dim_branches` |
| `clean_customers.csv` | 320 | Clean customers preserving `2` blank contact fields as NULLable -> loaded to MySQL `Customers` |
| `clean_accounts.csv` | 418 | Valid accounts (`1` overdraft retained) -> FK lookup for Member 2 Transaction ETL & MySQL `Accounts` |
| `invalid_master_records.csv` | 2 | Rejected `ACC00011` (`MISSING_CUSTOMER_REFERENCE:CUST9999`) & `ACC00021` (`MISSING_BRANCH_REFERENCE`) -> drives Member 2 `TXN001418` quarantine |
| `master_cleaning_summary.csv` | 3 | Count reconciliation table confirming zero unaccounted rows |
| `master_data_quality_report.csv` | 19 | Column-level null, uniqueness, and dtype metrics across all 3 master tables |
| `handover_comparison_report.csv` | 3 | Confirms exact primary-key set match (`only_in_regenerated=0`, `only_in_handover=0`) |
