# Day 02 | Member 3 · Banking database
Channabasava · Missions 02 and 03

## Handover for risk detection
Use the four master and transaction CSVs in [the final handover](../output/final_handover/). The revised sample has 320 customers, 12 branches, 418 accounts and 1,258 transaction attempts. Join on account_id. Source account_status is also available from Accounts. All matched attempts in this snapshot are on active accounts. Review rejected data or test R06 with a separate labelled fixture.

## MySQL 8.0.16+ workflow
For a fresh instance, run SQL_Scripts/01 first, then 02 through 05 in order from a trusted MySQL client launched at the repository root with local file loading permitted. Filenames begin with the sequence number. Use an empty project database for the loads. Check SHOW WARNINGS after each import. The public CSV loaders replace the original literal inserts to avoid duplicating individual records. Use the validation checks in 06 and 07, create indexes once with 08 and run the 15 read-only investigations in 09. For an already populated database, skip initial loading and index creation. Verify counts against the current handover first.

The public result files are aggregate reference outputs computed with SQLite equivalents using integer paise. Per-account and per-customer results should stay local. Workbench screenshots 05–07 document the updated table counts, integrity checks and successful execution of the local investigation script. See [testing notes](Documentation/Testing_and_Errors.md) for the remaining CSV loader test.
