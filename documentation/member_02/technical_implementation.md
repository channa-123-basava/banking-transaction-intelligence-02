# Member 02 Technical Implementation

## 1. Problem Solved

Prevents duplicate loading, preserves disputed conflicting transaction IDs in quarantine, investigates negative amounts instead of assuming every negative transaction is junk, enforces account foreign keys before MySQL insert, and routes inactive/blocked transaction attempts to risk analytics (`Member 4`).

## 2. Important Modules & Functions

- Original scripts preserved in `Python/`:
  - `exploration.py`, `data_cleaning.py`, `data_cleaning02.py`, `data_validation.py`, `prepare_final_data.py`, `consolidated_quality_report.py`, `create_handover.py`, `verify_final_data.py`.
- Integrated pipeline in `src/member_02_transaction_etl/transaction_etl.py`:
  - `_classify_negative_amount(tx_type, amount)` -> distinguishes `NEGATIVE_CREDIT_POSSIBLE_REVERSAL_REVIEW`, `NEGATIVE_DEBIT_INVALID`, and `ZERO_AMOUNT_INVALID`.
  - `_file_sha256(path)` -> tracks exact raw input fingerprint inside `etl_run_checkpoint.json`.
  - `run_mission_02(raw_transactions_path, clean_accounts_path, invalid_accounts_path, raw_accounts_path, output_dir) -> Mission02Result` -> orchestrates Stages 1–3, accepts both `invalid_accounts.csv` (`account_id`) and `invalid_master_records.csv` (`record_key`) from Member 1, verifies conservation of all `1,503` rows (`reconciliation_passed=True`), and writes all ETL outputs.

## 3. Connection to Other Members

- **Consumes from Member 1:** `clean_accounts.csv` (`418`), `invalid_master_records.csv` (`ACC00011`, `ACC00021`), plus `Data/Raw/accounts.csv` status lookup.
- **Delivers to Member 3 (MySQL):** `cleaned_transactions.csv` (`1,258` accepted active-account rows — zero quarantined or inactive rows).
- **Delivers to Member 4 (Detection Engine):** Both `cleaned_transactions.csv` (`1,258`) and `inactive_blocked_transactions.csv` (`227`) so all 7 rules (`R01`–`R07`) evaluate cleanly.
