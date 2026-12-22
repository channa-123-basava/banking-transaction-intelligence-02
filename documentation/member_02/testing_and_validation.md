# Member 02 Testing & Validation

- **Tests Executed:** `pytest -v tests/test_02_transaction_etl.py` -> **2 passed, 0 failed**.
- **Verified Behaviors:**
  1. `test_transaction_etl_edge_cases_on_synthetic_fixtures`: Tested exact dedupe, conflicting TXN quarantine (`SYN_T012`), missing FK quarantine (`SYN_T011 -> SYN_A999`), negative credit reversal triage (`SYN_T013`), invalid time (`SYN_T014`), inactive/blocked isolation (`SYN_T009`, `SYN_T010`), failed & pending status retention, and exact record conservation.
  2. `test_canonical_etl_matches_handover_counts`: Verified canonical dataset counts (`1,503 -> 1,258` accepted, `3` quarantined, `227` inactive/blocked) match `final_handover/final_transactions.csv` (`100%` exact `transaction_id` set equality).
