# Power BI Data Model Specification

## 1. Architecture Pattern: Star Schema + Investigation Mart

The reporting layer in `dashboard/datasets/` separates core accepted banking activity (`fact_transactions`, `1,258` rows) from combined suspicious-activity investigation records (`transaction_investigation_table`, `1,485` rows spanning `1,258` accepted + `227` inactive/blocked transactions held during ETL).

```mermaid
erDiagram
    DIM_CUSTOMERS ||--o{ DIM_ACCOUNTS : "customer_id (1:N)"
    DIM_BRANCHES ||--o{ DIM_ACCOUNTS : "branch_name (1:N)"
    DIM_ACCOUNTS ||--o{ FACT_TRANSACTIONS : "account_id (1:N)"
    DIM_ACCOUNTS ||--o{ ACCOUNT_RISK_SUMMARY : "account_id (1:0..1)"
    DIM_DATE ||--o{ FACT_TRANSACTIONS : "transaction_date (1:N)"
    FACT_TRANSACTIONS ||--o{ TRANSACTION_INVESTIGATION_TABLE : "transaction_id (1:1 accepted)"
```

## 2. Core Model Tables & Primary Keys

| Table Name | Source File | Granularity | Key Column(s) | Rows |
| :--- | :--- | :--- | :--- | ---: |
| `dim_customers` | `dashboard/datasets/dim_customers.csv` | One row per clean customer | `customer_id` (PK) | 320 |
| `dim_branches` | `dashboard/datasets/dim_branches.csv` | One row per branch | `branch_id` (PK), `branch_name` (Unique) | 12 |
| `dim_accounts` | `dashboard/datasets/dim_accounts.csv` | One row per clean account | `account_id` (PK), `customer_id` (FK), `branch_name` (FK) | 418 |
| `fact_transactions` | `dashboard/datasets/fact_transactions.csv` | One row per MySQL-accepted transaction | `transaction_id` (PK), `account_id` (FK) | 1,258 |
| `transaction_investigation_table` | `dashboard/datasets/transaction_investigation_table.csv` | Transaction + alert enrichment across both streams | `transaction_id` | 1,485 |
| `suspicious_transactions` | `reports/mission_04/suspicious_transactions.csv` (or via mart) | One row per flagged transaction | `transaction_id` | 255 |
| `account_risk_summary` | `reports/mission_04/account_risk_summary.csv` (or via mart) | One row per flagged account | `account_id` | 76 |

## 3. Pre-Aggregated Analytical Views (Optional Direct Binding)

To simplify visual validation and allow instant CSV verification outside Power BI Desktop, `dashboard_prep.py` also exports:
- `daily_transaction_trends.csv` (82 dates)
- `monthly_transaction_trends.csv` (3 months: `2026-10`, `2026-11`, `2026-12`)
- `top_10_active_accounts.csv` (10 rows)
- `transaction_mode_analysis.csv` (5 modes: `upi`, `imps`, `card`, `neft`, `atm`)
- `failed_transaction_analysis.csv` (102 account-mode-branch rows)
- `branch_wise_activity.csv` (12 branches)
- `risk_category_distribution.csv` (3 categories: `High Risk`, `Medium Risk`, `Low Risk`)
- `suspicious_rule_distribution.csv` (7 rules: `R01`–`R07`)
- `kpi_summary.csv` (9 headline reconciliation metrics)

## 4. Relationship Rules & Cross-Filtering

1. `dim_customers[customer_id]` -> `dim_accounts[customer_id]`
   - Cardinality: **One-to-Many (1:*)**
   - Cross-filter direction: **Single**
2. `dim_branches[branch_name]` -> `dim_accounts[branch_name]`
   - Cardinality: **One-to-Many (1:*)**
   - Cross-filter direction: **Single**
   - Note: Branch names were standardized during Master Data Management (`branch_name` has 12 unique values matching `dim_branches`).
3. `dim_accounts[account_id]` -> `fact_transactions[account_id]`
   - Cardinality: **One-to-Many (1:*)**
   - Cross-filter direction: **Single**
4. `Dim_Date[Date]` -> `fact_transactions[transaction_date]`
   - Cardinality: **One-to-Many (1:*)**
   - Cross-filter direction: **Single**
5. `dim_branches[branch_name]` -> `transaction_investigation_table[branch_name]`
   - Keep this relationship **Active** on Overview/Investigation pages *only if* `transaction_investigation_table` is sliced independently of `dim_accounts` (note that `transaction_investigation_table` includes `ACC00021`, which was rejected from `dim_accounts`, so joining `transaction_investigation_table[account_id]` to `dim_accounts[account_id]` would leave `ACC00021` unmapped unless joined via a left relationship or disconnected mart). Keeping `transaction_investigation_table` linked by `Date`, `branch_name`, `transaction_mode`, and `risk_category` avoids dropping the `ACC00021` R06 investigation rows!

## 5. Data Type & NULL Conventions

- `dim_customers[email]` and `dim_customers[phone_number]` contain legitimate blank/NULL values (2 customers). Display as `"Not Provided"` in UI tooltips only; preserve NULLs in the data model.
- `dim_accounts[available_balance]` uses Decimal Currency (`INR`); negative balances (e.g., `ACC00016` overdraft `-3493.85`) are intentionally retained.
- `transaction_investigation_table[risk_category]` sets unflagged transactions to `"Normal / Unflagged"` and flagged alerts to `"High Risk"`, `"Medium Risk"`, or `"Low Risk"`.
