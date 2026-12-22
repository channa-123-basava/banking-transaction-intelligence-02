# Member 01 Technical Implementation

## 1. Problem Solved

Raw banking master files cannot be trusted blindly for SQL foreign keys or BI dimensions:
- An account referencing a non-existent customer (`ACC00011 -> CUST9999`) would crash MySQL foreign-key ingestion (`Transactions -> Accounts -> Customers`).
- An account mapped to an unrecognized branch (`ACC00021`) would corrupt branch-level aggregations.
- Conversely, aggressively rejecting missing optional emails/phones or negative current/savings overdraft balances (`ACC00016 = -3,493.85`) would erase valid banking records.

## 2. Important Modules & Functions

- `member1_master_data/config.py`: Centralizes `DatasetSpec`, valid `ACCOUNT_TYPES`, valid `ACCOUNT_STATUSES`, output file names, and state/city canonical mappings.
- `member1_master_data/validators.py`:
  - `clean_whitespace()`, `standardize_city()`, `standardize_state()`, `parse_valid_date()`, `parse_numeric_balance()`.
  - `validate_email()`, `validate_phone()`, `validate_branch_record()`, `validate_customer_record()`, `validate_account_record()`.
- `member1_master_data/inspect_master_data.py`:
  - `inspect_dataset()` and `inspect_all_datasets()` computing row counts, missing values, exact duplicate rows, duplicate primary keys, and generating schema/quality/duplicate CSV reports read-only.
- `src/member_01_master_data/master_pipeline.py`:
  - `run_mission_01(raw_dir, output_dir, handover_dir, max_date) -> Mission01Result`: Executes branch -> customer -> account dependency validation in topological order, writes `clean_*.csv`, `invalid_master_records.csv`, `master_data_quality_report.csv`, `master_cleaning_summary.csv`, and `handover_comparison_report.csv`.

## 3. Connection to Downstream Members

- **To Member 2 (`src/member_02_transaction_etl/transaction_etl.py`):** Provides `clean_accounts.csv` (`418` valid accounts) and `invalid_master_records.csv` (`ACC00011`, `ACC00021`), enabling Member 2 to quarantine `TXN001418` (referencing `ACC00011`).
- **To Member 3 (`database/seed_or_load_data.py`):** Provides `clean_branches.csv` (`12`), `clean_customers.csv` (`320` with blank contact fields converted to SQL `NULL`), and `clean_accounts.csv` (`418`).
- **To Member 5 (`src/member_05_dashboard/dashboard_prep.py`):** Supplies clean master attributes for `dim_customers`, `dim_accounts`, and `dim_branches`.
