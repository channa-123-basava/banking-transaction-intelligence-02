# Power BI Dashboard Layout & Implementation Guide

## 1. Visual Hierarchy & Design Principles

- **Theme:** High-contrast clean analytical layout (monochrome slate/navy headers with clear risk severity indicators: Crimson = High Risk, Amber = Medium Risk, Steel Blue = Low Risk).
- **Important Investigative Disclaimer Banner:** Include a subtitle note on Risk pages: *"Alert indicates investigation priority, NOT proof of fraud."*
- **Pipeline Ground Truth Numbers (Unfiltered Baseline from `kpi_summary.csv`):**
  - Total Accepted Transactions: `1,258`
  - Total Debit Amount: `2,481,814.84`
  - Total Credit Amount: `884,042.03`
  - Failed Transactions (Accepted Stream): `108`
  - Total Suspicious Transaction Alerts (Both Streams): `255` (`28` accepted stream + `227` inactive/blocked ETL review stream)
  - High-Risk Accounts: `6`

## 2. Global Slicers (Filters Required)

Place horizontally across the top header or in a collapsible left filter rail:

1. **Date** (`Dim_Date[Date]` - Between/Dropdown date range slicer; `2026-10-01` to `2026-12-20`)
2. **Branch** (`dim_branches[branch_name]` - Multi-select dropdown covering all 12 standardized branches)
3. **Transaction Mode** (`fact_transactions[transaction_mode]` and synced `transaction_investigation_table[transaction_mode]` covering `upi`, `imps`, `card`, `neft`, `atm`)
4. **Risk Category** (`transaction_investigation_table[risk_category]` covering `High Risk`, `Medium Risk`, `Low Risk`, `Normal / Unflagged`)
5. *(Optional Investigation Stream Toggle)*: `transaction_investigation_table[source_stream]` (`FINAL_ACCEPTED` vs `ETL_INACTIVE_BLOCKED_REVIEW`)

## 3. Recommended Page Structure

### Page 1: Executive Banking Overview
- **Top Row — 6 Required KPI Cards:**
  1. `[Total Transaction Count]` (`1,258`)
  2. `[Total Debit Amount]` (`₹2,481,814.84`)
  3. `[Total Credit Amount]` (`₹884,042.03`)
  4. `[Failed Transactions]` (`108`)
  5. `[Suspicious Transactions]` (`255`)
  6. `[High-Risk Accounts]` (`6`)
- **Chart 1 — Daily Transaction Trends** (Line + Clustered Column Chart):
  - X-Axis: `daily_transaction_trends[transaction_date]` (or `Dim_Date[Date]`)
  - Y-Axis (Column): `Total Transaction Count`
  - Line Y-Axis: `Total Debit Amount`, `Total Credit Amount`
- **Chart 2 — Monthly Transaction Trends** (Clustered Column Chart):
  - X-Axis: `monthly_transaction_trends[year_month]` (`2026-10`, `2026-11`, `2026-12`)
  - Values: `debit_amount`, `credit_amount`, secondary line `transaction_count`
- **Chart 3 — Transaction Mode Analysis** (Horizontal Bar + Donut / Clustered Bar):
  - Axis: `transaction_mode_analysis[transaction_mode]` (`upi` `478`, `imps` `249`, `card` `214`, `neft` `179`, `atm` `138`)
  - Values: `transaction_count`, `total_amount`
- **Chart 4 — Branch-Wise Transaction Activity** (Clustered Bar Chart):
  - Axis: `branch_wise_activity[branch_name]` (all 12 branches)
  - Values: `transaction_count`, `total_amount`

### Page 2: Account Performance & Failure Diagnostics
- **Chart 5 — Top 10 Active Accounts** (Horizontal Bar Chart):
  - Axis: `top_10_active_accounts[account_id]` (Top: `ACC00066` with `11` tx; `ACC00050` with `10` tx / `₹570,158.98`)
  - Values: `transaction_count`, Tooltip: `customer_id`, `branch_name`, `total_amount`
- **Chart 6 — Failed Transaction Analysis** (Stacked Bar / Matrix):
  - Rows: `failed_transaction_analysis[branch_name]` -> `transaction_mode` -> `account_id`
  - Values: `failed_count`, `failed_amount`
  - Complement with Failure Rate KPI card (`108 / 1,258 = 8.58%`)

### Page 3: Suspicious Activity & Risk Investigation
- **Chart 7 — Risk Category Distribution** (Donut / Stacked Bar Chart):
  - Legend: `risk_category_distribution[risk_category]`
  - Values: `flagged_transaction_count` (`Medium Risk`: `223`, `High Risk`: `19`, `Low Risk`: `13`)
  - Tooltips: `unique_accounts_affected`, `total_flagged_amount`, `pct_of_alerts`
- **Chart 8 — Suspicious Transaction Rule Distribution** (Horizontal Bar Chart):
  - Y-Axis: `suspicious_rule_distribution[rule_id]` (`R01` through `R07`)
  - Stacked X-Axis Values: `final_accepted_alerts`, `inactive_blocked_stream_alerts`
  - Tooltips: `description`, `rule_weight`, `unique_accounts_flagged`, `evaluable_status`
- **Detailed Transaction Investigation Table** (Interactive Power BI Table visual):
  - Source: `transaction_investigation_table.csv` (filtered by Risk Category != `"Normal / Unflagged"` by default, or switchable to all `1,485` rows)
  - Columns: `transaction_id`, `account_id`, `customer_id`, `branch_name`, `account_status`, `transaction_date`, `transaction_type`, `transaction_amount`, `transaction_mode`, `transaction_location`, `transaction_status`, `detection_rule_id`, `risk_category`, `risk_score`, `reason_for_flagging`, `investigation_status`, `source_stream`
  - Conditional Formatting: Background pill tint on `risk_category` (`High Risk`, `Medium Risk`, `Low Risk`) and data bars on `risk_score` (`0–100`).

## 4. Direct MySQL Connection Option

When MySQL (`Banking_Transaction_System`) is configured and running (see [installation_and_execution_guide.md](../../documentation/architecture/installation_and_execution_guide.md)), Power BI Desktop can alternatively connect to `127.0.0.1:3306 / Banking_Transaction_System` using the MySQL Connector/NET to import `Customers`, `Branches`, `Accounts`, and `Transactions`, while importing `suspicious_transactions.csv` and `account_risk_summary.csv` from `reports/mission_04/` for risk enrichment.
