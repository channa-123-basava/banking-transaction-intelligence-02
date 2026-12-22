# Member 04 Challenges & Solutions

1. **Challenge — Rules `R03` and `R06` Live on Inactive/Blocked Transactions Filtered Out Before MySQL:**
   - *Problem:* Running detection only on `final_transactions.csv` (`1,258` active-account rows) showed `0` alerts for `R03` and `R06` because `ACC00025` (`12` tx on `2026-12-15`) and all `Inactive`/`Blocked` accounts are isolated during Stage 2 ETL.
   - *Solution:* Configured `run_mission_04()` to evaluate both `FINAL_ACCEPTED` and `ETL_INACTIVE_BLOCKED_REVIEW` while stamping `source_stream` transparently on every alert.
2. **Challenge — Avoiding `KeyError` on Minimal DataFrames Without `account_status`:**
   - *Problem:* Direct unit calls passing raw transaction DataFrames lacked a denormalized `account_status` column.
   - *Solution:* Updated `detect_suspicious_transactions()` to fall back cleanly to `accounts_df["account_status"]` when `transactions_df` omits `account_status`.
3. **Challenge — Honest Geo Evaluation (`R04`) Without Inventing Coordinates:**
   - *Problem:* Unmapped locations must not be silently assigned fake coordinates.
   - *Solution:* Added explicit `config/location_coordinates.csv` lookup and counted unmapped transitions in `r04_not_evaluable_count` (`0` unmapped pairs on canonical data; `1` explicitly recorded in synthetic missing-city unit test).
