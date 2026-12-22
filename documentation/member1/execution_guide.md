# Member 1 – Execution Guide

**Project:** Banking Transaction Intelligence
**Role:** Member 1 – Master Data Cleaning (`day02/siddiq`)

---

## 1. Prerequisites

- **Python:** `3.12+`
- **Required packages:** `pandas`, `pytest` (for testing)
- **Local Windows environment note:** On this machine, `pandas` (`3.0.2`) and `pytest` (`9.2.0`) are installed under Python 3.14:
  ```powershell
  C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe
  ```

---

## 2. Place Input Datasets

Before running cleaning on real data, place the three CSV files in `data/raw/` (never checked into Git):

- `data/raw/customer_master.csv`
- `data/raw/account_master.csv`
- `data/raw/branch_master.csv`

---

## 3. Execution Commands

### A. Run Automated Tests
```powershell
C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe -m pytest member1_master_data/tests/test_master_data.py -v
```

### B. Inspect Only (Schema, Quality, Duplicates)
```powershell
C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe member1_master_data/clean_master_data.py --inspect-only
# or standalone inspection CLI:
C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe member1_master_data/inspect_master_data.py
```

### C. Dry Run (Terminal Summary Without Writing Outputs)
```powershell
C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe member1_master_data/clean_master_data.py --dry-run
```

### D. Full Master Data Inspection & Cleaning
```powershell
C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe member1_master_data/clean_master_data.py
```

### E. Custom Directories or Individual Input Files
```powershell
C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe member1_master_data/clean_master_data.py `
  --raw-dir path\to\raw `
  --cleaned-dir path\to\cleaned `
  --invalid-dir path\to\invalid `
  --reports-dir path\to\reports
```

Individual overrides: `--customer-file`, `--account-file`, `--branch-file`.

---

## 4. Expected Generated Files (Full Clean Mode)

- `data/cleaned/clean_customers.csv`
- `data/cleaned/clean_accounts.csv`
- `data/cleaned/clean_branches.csv`
- `data/invalid/invalid_customers.csv`
- `data/invalid/invalid_accounts.csv`
- `data/invalid/invalid_branches.csv`
- `data/reports/master_data_schema_report.csv`
- `data/reports/master_data_quality_report.csv`
- `data/reports/master_data_duplicate_report.csv`
- `data/reports/master_data_validation_report.csv`
- `data/reports/master_data_processing_summary.csv`
- `data/reports/referential_integrity_report.csv`

*(Exit code is `0` when all inputs are readable and `1` if any input file is missing, empty, or unreadable.)*
