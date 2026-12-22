# Synthetic Edge-Case Test Fixtures (`data/test_fixtures/`)

**IMPORTANT LABEL:** ALL CSV files in this folder are **100% SYNTHETIC TEST FIXTURES** created strictly for automated unit and edge-case testing (`tests/`). They are NOT real banking records and are kept completely isolated from `Data/Raw/` and `final_handover/`.

## Included Fixture Sets

- `synthetic_branches.csv` — 2 clean branches + 1 branch-ID duplicate case.
- `synthetic_customers.csv` — Valid customers, blank nullable email/phone, duplicate ID, and malformed email/date cases.
- `synthetic_accounts.csv` — Active savings, overdraft negative-balance current account, inactive account, blocked account, missing customer FK, and mismatched branch name.
- `synthetic_transactions.csv` — Covers exact duplicates, conflicting TXN IDs, missing FK account, reversal/negative vs invalid zero/negative amounts, invalid timestamps, pending/failed statuses, and triggers for all 7 detection rules (`R01`–`R07`) plus an unknown location for `R04` non-evaluable testing.
