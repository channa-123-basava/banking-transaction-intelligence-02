# Member 03 Input & Output Explanation

## 1. Inputs

- `clean_branches.csv` (`12` rows) -> `Branches`
- `clean_customers.csv` (`320` rows, `2` blank email/phone -> SQL `NULL`) -> `Customers`
- `clean_accounts.csv` (`418` rows, overdraft balance allowed) -> `Accounts`
- `cleaned_transactions.csv` (`1,258` accepted rows) -> `Transactions`

## 2. Target Outputs When MySQL Connection Is Active (`reports/mission_03/`)

- `database_verification_report.csv` — verifies CSV row count == MySQL `COUNT(*)` (`12 / 320 / 418 / 1,258`).
- `queries/01_total_transactions_per_account.csv` through `queries/15_accounts_activity_increased_mom.csv` — tabular outputs of all 15 SQL investigation queries.

*(Note: When MySQL credentials are unavailable, no SQLite database or fake SQL query CSVs are generated.)*
