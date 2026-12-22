# Member 1 – Challenges and Solutions

**Project:** Banking Transaction Intelligence
**Role:** Member 1 – Master Data Cleaning (`day02/siddiq`)

---

## 1. Missing Real Input Datasets
- **Challenge:** The repository currently contains no real CSV or Excel datasets in `data/raw/` (`customer_master.csv`, `account_master.csv`, `branch_master.csv` are absent).
- **Solution:** Built strict non-destructive error handling (`MISSING_FILE`, `EMPTY_FILE`, `NO_DATA_ROWS`, `READ_ERROR`) that generates valid empty output schemas and summary reports without crashing or fabricating bank records. Automated tests validate all rules against isolated `tmp_path` synthetic fixtures only.
- **Limitation:** End-to-end cleaning on actual banking data has not been run yet and awaits real CSV files in `data/raw/`.

## 2. Conflicting Duplicate Primary Keys vs. Exact Duplicates
- **Challenge:** Duplicate primary keys fall into two fundamentally different categories: identical repeat rows versus conflicting records that share an ID (`customer_id`, `account_id`, or `branch_id`) but disagree on non-key attributes. Arbitrarily picking the first or last conflicting row silently corrupts master data.
- **Solution:** `_apply_duplicate_and_conflict_checks` computes canonical standardized signatures per row. Identical repeats keep the first valid record and reject subsequent copies (`EXACT_DUPLICATE_ROW`), whereas conflicting primary keys reject **all** occurrences (`CONFLICTING_DUPLICATE_*_ID`) and log the conflict in `referential_integrity_report.csv`.

## 3. Ambiguous Branch Name References
- **Challenge:** Account Master joins to Branch Master via `branch_name` rather than `branch_id`. Formatting inconsistencies (`"  fort   mumbai "` vs. `"Fort Mumbai"`) break naive matching, and two distinct `branch_id`s sharing the same `branch_name` create join ambiguity.
- **Solution:** Both Branch Master and Account Master pass through `standardize_branch_name` before matching. Branch Master checks whether multiple `branch_id`s share the same standardized `branch_name` and rejects ambiguous entries (`CONFLICTING_BRANCH_NAME`), causing referencing accounts to be flagged `AMBIGUOUS_BRANCH_REFERENCE` rather than linked incorrectly.

## 4. Negative Account Balances
- **Challenge:** Rejecting all negative `available_balance` values automatically discards legitimate `Current` overdraft accounts or `Savings` fee-overdraft anomalies needing investigation.
- **Solution:** `validate_balance` validates numeric format (handling thousand separators and currency prefixes) while allowing negative numeric values through to `clean_accounts.csv` (when otherwise valid) and recording `NEGATIVE_BALANCE_OVERDRAFT_REVIEW` / `NEGATIVE_BALANCE_REVIEW` entries in `master_data_validation_report.csv` and `master_data_processing_summary.csv`.

## 5. Pandas Type Coercion & Ragged CSV Rows
- **Challenge:** Default `pd.read_csv()` converts phone numbers or numeric IDs into floats when missing values exist, strips leading zeros, and raises `ParserError` on ragged CSV lines.
- **Solution:** `read_csv_safely` reads raw rows via Python's `csv.reader` with encoding fallback (`utf-8-sig`, `utf-8`, `cp1252`), normalizes ragged rows to header width while counting `malformed_row_count`, and constructs string-typed Pandas DataFrames preserving raw values verbatim.

## 6. Multiple Python Installations in Local Environment
- **Challenge:** Default `python` on `PATH` points to Python 3.12 (without `pandas` or `pytest`), whereas `pandas` (`3.0.2`) and `pytest` (`9.2.0`) are installed under Python 3.14.
- **Solution:** Kept `config.py`, `validators.py`, and safe CSV reading cleanly layered, verified all code and tests under `C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe`, and documented the interpreter path in `execution_guide.md`.
