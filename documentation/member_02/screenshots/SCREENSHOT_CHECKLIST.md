# Member 02 Screenshot Evidence Checklist

Pending manual screen captures for Member 02 demonstration (do not fabricate images):

1. `M02_raw_vs_cleaned_counts.png` — Terminal execution of `python src/member_02_transaction_etl/transaction_etl.py` showing `1,503 -> 1,258` reconciliation.
2. `M02_quarantined_records.png` — Preview of `reports/mission_02/quarantined_transactions.csv` highlighting `TXN000009` (conflicting duplicate) and `TXN001418` (`ACC00011`).
3. `M02_checkpoint_and_pytest.png` — `etl_run_checkpoint.json` and `pytest -v tests/test_02_transaction_etl.py` passing output.
