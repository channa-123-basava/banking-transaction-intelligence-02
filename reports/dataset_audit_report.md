# Phase 1 – Complete Dataset Audit Report

**Project:** Banking Transaction Intelligence and Data Engineering  
**Audit Date:** 2026-12-22  
**Sources Audited:** `Data/Raw/` (from `origin/main` PR #1 `day02/premchand`) and `final_handover/` (`final_handover.zip`, identical to `output/final_handover/`)

---

## 1. Raw vs. Processed Dataset Provenance

- **Original Raw Datasets (`Data/Raw/`):** Confirmed present in the repository (`customers.csv` = `320` rows, `accounts.csv` = `420` rows, `branches.csv` = `12` rows, `transactions.csv` = `1,503` rows). Per `Data/README.md`, all records are fictional synthetic banking practice records.
- **Canonical Handover Package (`final_handover/` & `data/handover/`):** Verified byte-for-byte SHA-256 parity with `output/final_handover/` on `origin/main`. Serves as the canonical cleaned baseline for downstream MySQL loading, SQL investigation, detection, and dashboarding while preserving all raw and rejected files untouched.

---

## 2. Dataset Schema, Type, Missing, Duplicate & Foreign-Key Audit

| Dataset | Stage | Rows | Cols | Duplicates | Missing Values | Foreign-Key & Quality Notes | Purpose |
|---|---|---:|---:|---:|---|---|---|
| `Data/Raw/branches.csv` | Raw | 12 | 5 | 0 | None | 12 unique `branch_id`s & `branch_name`s | Original raw branch master |
| `Data/Raw/customers.csv` | Raw | 320 | 7 | 0 | `email`: 1, `phone_number`: 1 | 320 unique `customer_id`s; 2 legitimate NULLs retained | Original raw customer master |
| `Data/Raw/accounts.csv` | Raw | 420 | 7 | 0 | None | 2 FK errors (`ACC00011` -> `CUST9999`, `ACC00021` -> `Unknown Branch`); `1` negative balance (`ACC00016`) | Original raw account master |
| `Data/Raw/transactions.csv` | Raw | 1,503 | 10 | 2 exact rows, 5 PK rows | `transaction_id`: 1, `account_id`: 1 | Contains 6 incomplete, 227 inactive/blocked acct rows, 3 zero/neg amounts, 3 invalid categories, 1 unknown acct, 2 conflicting `TXN000009` | Original raw transaction log |
| `final_handover/clean_branches.csv` | Processed | 12 | 5 | 0 | None | 100% valid (`branch_id`, `branch_name`, `city`, `state`, `branch_manager`) | Canonical Branch table |
| `final_handover/clean_customers.csv` | Processed | 320 | 7 | 0 | `email`: 1 (NULL), `phone_number`: 1 (NULL) | 319/319 populated emails & phones valid; NULLs preserved as SQL NULL | Canonical Customer table |
| `final_handover/clean_accounts.csv` | Processed | 418 | 7 | 0 | None | 418/418 valid customer & branch FKs; `ACC00016` negative balance retained for review | Canonical Account table |
| `final_handover/invalid_accounts.csv` | Rejected | 2 | 8 | 0 | None | `ACC00011` (missing `CUST9999`), `ACC00021` (`Unknown Branch`) | Rejected Account audit table |
| `final_handover/final_transactions.csv` | Processed | 1,258 | 11 | 0 | None | 1,258/1,258 valid `account_id` FKs across 347 active accounts; amounts `35.54`–`275,000.00`; dates `2026-10-01`–`2026-12-21` | Canonical MySQL `Transactions` table |
| `final_handover/quarantined_transactions.csv` | Quarantined | 3 | 12 | 0 | None | 2 conflicting `TXN000009` (`ACC00239`: `1160.32` vs `1170.32`) + 1 `TXN001418` (`ACC00011`) | Quarantined investigation table |

---

## 3. Preserved Data-Handling Rules

1. Missing `email` (`CUST0008`) and `phone_number` (`CUST0019`) are retained as `SQL NULL` rather than fabricated.
2. Negative account balance (`ACC00016`, `Savings`) is retained and flagged for domain review rather than silently dropped.
3. `ACC00011` (`CUST9999`) and `ACC00021` (`Unknown Branch`) remain separated in `invalid_accounts.csv`.
4. `TXN000009` (two conflicting amounts) and `TXN001418` (`ACC00011`) remain quarantined in `quarantined_transactions.csv` and are never loaded into the accepted `Transactions` table.
5. Negative/zero transaction amounts (`TXN000101` `-1250.00`, `TXN000102` `-500.00`, `TXN000103` `0.00`) and inactive/blocked account transactions (`227` rows including `ACC00025` for Rules R03 & R06) are preserved in ETL outputs for audit and rule evaluation rather than deleted.
