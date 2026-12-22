# Member 02 Input & Output Explanation

## 1. Inputs

- `Data/Raw/transactions.csv` (`1,503` raw rows)
- Member 1 clean/invalid accounts (`418` valid accounts + `2` rejected `ACC00011`, `ACC00021`) + `Data/Raw/accounts.csv` (for Inactive/Blocked lookup)

## 2. Generated Outputs (`reports/mission_02/`)

| Output File | Count | Downstream Role |
| :--- | ---: | :--- |
| `cleaned_transactions.csv` | 1,258 | Exact MySQL `Transactions` load (`Member 3`) & accepted detection input (`Member 4`) |
| `quarantined_transactions.csv` | 3 | Conflicting `TXN000009` (`2` rows) & broken FK `TXN001418 -> ACC00011` (`1` row); blocked from MySQL |
| `inactive_blocked_transactions.csv` | 227 | Active investigation queue passed to Member 4 for `R06` (`Inactive/Blocked Accounts`) and `R03` (`ACC00025`) |
| `invalid_transactions.csv` | 242 | Full audit trail of `2` exact dupes + `6` incomplete + `234` Stage 2 invalid/review entries with `rejection_reason` & `amount_classification` |
| `transaction_quality_report.csv` | 7 | Stage-by-stage reconciliation breakdown matching handover audit |
| `etl_processing_summary.csv` | 1 | High-level metric summary confirming `reconciliation_passed=True` |
| `etl_run_checkpoint.json` | 1 | SHA-256 input fingerprint and counts enabling safe restart verification |
