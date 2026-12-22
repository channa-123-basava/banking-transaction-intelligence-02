# Member 05 Challenges & Solutions

1. **Challenge — Connecting `ACC00021` Alerts (`ETL_INACTIVE_BLOCKED_REVIEW`) in Power BI Star Schema:**
   - *Problem:* `ACC00021` was rejected from `dim_accounts` (`418` rows) for branch mismatch, yet had `5` blocked/inactive transaction attempts flagged by Member 4 under Rule `R06` (`transaction_investigation_table`). Linking `transaction_investigation_table[account_id]` directly as an active Many-to-One relationship to `dim_accounts` would hide `ACC00021` under `(Blank)`.
   - *Solution:* Kept `transaction_investigation_table` sliced via `Date`, `branch_name`, `transaction_mode`, and `risk_category` while documenting inactive `account_id` filtering clearly in `powerbi_data_model.md`.
2. **Challenge — Cross-Member Integration Discovery (`invalid_accounts.csv` vs `invalid_master_records.csv`):**
   - *Problem:* First run of `demo/run_demo.py` caught a column mismatch (`account_id` vs `record_key`) between Member 1 live exports and Member 2 ETL expectations.
   - *Solution:* Updated Member 2 ETL schema reader, re-ran `demo/run_demo.py`, and achieved clean Stage 1–9 completion (`exit 0`).
3. **Challenge — Honest Power BI Deliverable Without Installed Software:**
   - *Problem:* `PBIDesktop.exe` is unavailable on the workstation.
   - *Solution:* Built all `14` verified CSV data marts, complete DAX script (`dax_measures.dax`), star-schema diagram, and visual instructions instead of fabricating a `.pbix` file.
