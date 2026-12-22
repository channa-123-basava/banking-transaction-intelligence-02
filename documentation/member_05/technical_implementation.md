# Member 05 Technical Implementation

## 1. Pipeline Implementation (`src/member_05_dashboard/dashboard_prep.py`)

`run_mission_05(...)` ingests upstream outputs from Missions 01, 02, and 04 and computes:
1. **Dimension & Core Fact CSVs:** `dim_customers.csv` (`320`), `dim_accounts.csv` (`418`), `dim_branches.csv` (`12`), `fact_transactions.csv` (`1,258`).
2. **8 Analytical Chart CSVs + KPI Summary:**
   - `daily_transaction_trends.csv` (`82` days)
   - `monthly_transaction_trends.csv` (`3` months: `2026-10`, `2026-11`, `2026-12`)
   - `top_10_active_accounts.csv` (`10` accounts; `#1 ACC00066` at `11` tx, `#2 ACC00050` at `10` tx / `INR 570,158.98`)
   - `transaction_mode_analysis.csv` (`5` channels: `upi` `478`, `imps` `249`, `card` `214`, `neft` `179`, `atm` `138`)
   - `failed_transaction_analysis.csv` (`102` grouped rows totaling `108` failed events)
   - `branch_wise_activity.csv` (`12` branches)
   - `risk_category_distribution.csv` (`High` `19`, `Medium` `223`, `Low` `13`)
   - `suspicious_rule_distribution.csv` (`R01`–`R07` breakdown)
3. **Detailed Investigation Table (`transaction_investigation_table.csv`):** Left-joins accepted transactions + inactive/blocked stream with detection alerts (`1,485` rows total), preserving unflagged (`None`) alongside flagged rows for full Power BI slicing.

## 2. End-to-End Integration (`demo/run_demo.py`)

Coordinates all 9 stages sequentially, validates handover parity after Stage 2 and ETL conservation after Stage 3 before executing downstream analytics, handles unavailable MySQL cleanly without fake outputs, and generates execution logs (`demo/logs/demo_run.log`) plus summary reports (`demo/final_results/`).
