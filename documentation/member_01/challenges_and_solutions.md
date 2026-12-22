# Member 01 Challenges & Solutions

1. **Challenge — Optional Contact NULLs vs Strict Email/Phone Validators:**
   - *Problem:* Standard strict validators reject empty email/phone strings, whereas the banking handover legitimately preserves `2` customers whose email and phone are missing (`SQL NULL`).
   - *Solution:* Added `_validate_customer_preserve_nullable_contacts()` in `master_pipeline.py` so blank contact fields pass cleanly (and are converted to SQL `NULL` during Member 3 MySQL ingestion) while non-blank malformed values are still rejected.
2. **Challenge — Legitimate Overdraft Balances (`ACC00016 = -3,493.85`):**
   - *Problem:* Naive `balance >= 0` filtering drops real overdraft current accounts.
   - *Solution:* `validate_account_record()` returns a review flag (`rev_flag=True`) without rejecting valid negative balances.
3. **Challenge — Handover `NoneType` Path Failure in Synthetic Tests:**
   - *Problem:* Calling `run_mission_01(..., handover_dir=None)` failed at `handover_dir / fname`.
   - *Solution:* Guarded comparison with `if handover_dir is not None:` so synthetic test fixtures execute independently of `final_handover/`.
