# Member 1 – Master Data Cleaning

Module ownership: **Mohammad Siddiq Shaik** (`day02/siddiq`)

## Module Structure

- `config.py`: Canonical paths, dataset schemas (`Customer Master`, `Account Master`, `Branch Master`), allowed domain mappings (`Savings`/`Current`, `Active`/`Inactive`/`Blocked`), state aliases, and validation patterns.
- `validators.py`: Reusable field-level standardization and validation helpers (email, phone, dates, whitespace/city/state/branch names, account type/status, numeric balance & negative-balance review flagging).
- `inspect_master_data.py`: Non-destructive inspection CLI and Pandas-backed helper module generating schema, quality, and duplicate reports without exposing PII.
- `clean_master_data.py`: End-to-end cleaning, exact duplicate & conflicting-key rejection, cross-dataset referential integrity validation (`Customers -> Accounts`, `Accounts -> Branches`), output generation, and CLI entrypoint.
- `tests/test_master_data.py`: Automated `pytest` suite using temporary synthetic fixtures only.

## Dependencies

- Python `3.12+`
- `pandas`
- `pytest` (for running automated tests)

## Expected Input Datasets (`data/raw/`)

- `customer_master.csv`: `customer_id, customer_name, email, phone_number, city, state, registration_date`
- `account_master.csv`: `account_id, customer_id, account_type, branch_name, account_open_date, account_status, available_balance`
- `branch_master.csv`: `branch_id, branch_name, city, state, branch_manager`

*(Original files in `data/raw/` are always opened read-only and preserved untouched.)*

## CLI Usage

Run full inspection + cleaning (default):
```bash
python member1_master_data/clean_master_data.py
```

Run inspection only:
```bash
python member1_master_data/clean_master_data.py --inspect-only
# or standalone inspector:
python member1_master_data/inspect_master_data.py
```

Run dry-run (no files written):
```bash
python member1_master_data/clean_master_data.py --dry-run
```

Run with custom directories:
```bash
python member1_master_data/clean_master_data.py --raw-dir path/to/raw --cleaned-dir path/to/cleaned --invalid-dir path/to/invalid --reports-dir path/to/reports
```

Run automated tests:
```bash
pytest member1_master_data/tests/test_master_data.py -v
```
