# Phase 1 – Dataset Reconciliation Report

**Project:** Banking Transaction Intelligence  
**Scope:** Reconciling `Data/Raw/`, `Data/cleaned/`, `Data/rejected/`, `reports/`, and `final_handover/`

---

## 1. How the Supplied Reports Relate Across Pipeline Stages

The handover package includes four summary CSVs produced at **three distinct pipeline stages**. Their counts must be read sequentially by stage rather than added together:

1. **`advanced_cleaning_summary.csv` (Master Data Cleaning Stage):**
   - `Branches`: `12` original -> `0` duplicates, `0` incomplete, `0` invalid -> **`12` clean** (`clean_branches.csv`)
   - `Customers`: `320` original -> `0` duplicates, `0` incomplete, `0` invalid -> **`320` clean** (`clean_customers.csv`, with 1 NULL email and 1 NULL phone intentionally retained)
   - `Accounts`: `420` original -> `0` duplicates, `0` incomplete, `2` invalid (`ACC00011`, `ACC00021` -> `invalid_accounts.csv`) -> **`418` clean** (`clean_accounts.csv`)

2. **`consolidated_quality_report.csv` (Stage 1 & 2 Transaction Cleaning + Master Cleaning Concatenation):**
   - Combines `cleaning_summary.csv` (rows 1–6) and `advanced_cleaning_summary.csv` (rows 7–9) into one table using `Report_Source`:
     - Original raw transactions: **`1,503`**
     - Exact duplicate rows removed: **`2`** (`duplicate_transactions.csv`)
     - Transactions after deduplication: **`1,501`** (`1,503 - 2 = 1,501`)
     - Clean transactions (before Stage 3 conflict/account-FK quarantine): **`1,261`** (`clean_transactions.csv`)
     - Incomplete transactions: **`6`** (`incomplete_transactions.csv`)
     - Invalid / review-held transactions: **`234`** (`invalid_transactions.csv`: `227` inactive/blocked account rows, `3` zero/negative amounts, `1` invalid type, `1` invalid mode, `1` invalid status, `1` unknown account ID)
     - **Stage 2 Check:** `1,261 + 6 + 234 = 1,501` (**exact match**)

3. **`data_validation_report.csv` & `final_data_preparation_summary.csv` (Stage 3 Final Quarantine Gate):**
   - Evaluates the `1,261` Stage-2 clean transactions:
     - Duplicate/conflicting transaction IDs: **`2`** (`TXN000009` on `ACC00239` with conflicting amounts `1160.32` vs `1170.32`)
     - Transactions linked to rejected accounts (`invalid_accounts.csv`): **`1`** (`TXN001418` on `ACC00011`)
     - Total quarantined rows: **`3`** (`quarantined_transactions.csv`)
     - Final accepted transactions ready for MySQL: **`1,258`** (`final_transactions.csv`)
     - **Stage 3 Check:** `1,258 + 3 = 1,261` (**exact match**)

---

## 2. Full Pipeline Flow Reconciliation

```text
Raw Transactions (1,503)
  ├── [-2] Exact duplicate rows -> duplicate_transactions.csv
  └── [1,501] Deduplicated transactions
        ├── [-6] Incomplete required fields -> incomplete_transactions.csv
        ├── [-234] Invalid/Review transactions -> invalid_transactions.csv
        │      (227 inactive/blocked account tx, 3 zero/neg amounts, 4 domain/FK errors)
        └── [1,261] Format-valid active-account transactions
              ├── [-3] Conflicting ID (2x TXN000009) & Rejected Acct (TXN001418) -> quarantined_transactions.csv
              └── [1,258] Final accepted transactions -> final_transactions.csv (MySQL ready)
```
