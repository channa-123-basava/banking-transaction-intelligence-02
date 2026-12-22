# Member 02 Challenges & Solutions

1. **Challenge — Multi-Stage Number Reconciliation Across Handover Reports:**
   - *Problem:* Combining Stage 1, Stage 2 (`234` = `227` inactive/blocked + `7` amount/attribute failures), and Stage 3 (`3` quarantine) naively caused double-counting confusion.
   - *Solution:* Modeled explicit non-overlapping buckets (`2 + 6 + 234 + 1,261 = 1,503` and `1,261 = 3 + 1,258`) in `etl_processing_summary.csv` and `dataset_reconciliation_report.md`.
2. **Challenge — Schema Interoperability with Member 1 Rejected Output:**
   - *Problem:* `final_handover/invalid_accounts.csv` uses column `account_id`, while live Mission 01 `invalid_master_records.csv` uses `record_key` + `dataset_name`.
   - *Solution:* Updated `transaction_etl.py` (discovered during live `demo/run_demo.py` integration test) to read both `account_id` and `record_key` filtered by `Account Master`.
3. **Challenge — Preserving R06 Fraud Evidence Without Breaking MySQL FK Constraints:**
   - *Problem:* Excluding `227` Inactive/Blocked attempts completely hides suspicious activity (`R06` & `ACC00025`).
   - *Solution:* Exported those `227` records into `inactive_blocked_transactions.csv` separately from `cleaned_transactions.csv`.
