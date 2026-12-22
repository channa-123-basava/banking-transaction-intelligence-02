# Member 1 – Architecture Documentation

**Project:** Banking Transaction Intelligence
**Scope:** Member 1 – Master Data Cleaning (`member1_master_data/`)

---

## 1. High-Level Pipeline Architecture

```mermaid
flowchart TD
    RAW["data/raw/*.csv (Read-Only)"] --> INSP["inspect_master_data.py<br/>Schema, Quality, Duplicate Checks"]
    INSP --> R1["master_data_schema_report.csv<br/>master_data_quality_report.csv<br/>master_data_duplicate_report.csv"]

    RAW --> CUST["clean_customers()<br/>validators.py + PK Conflict Check"]
    RAW --> BR["clean_branches()<br/>validators.py + PK & Branch Name Checks"]

    CUST -->|"CustomerLookupInfo<br/>(valid / conflicting / rejected IDs)"| ACC["clean_accounts()<br/>validators.py + FK Relationship Checks"]
    BR -->|"BranchLookupInfo<br/>(valid / conflicting / rejected names)"| ACC

    CUST --> OUTC["data/cleaned/clean_customers.csv"]
    CUST --> OUTI["data/invalid/invalid_customers.csv"]
    BR --> OUTCB["data/cleaned/clean_branches.csv"]
    BR --> OUTIB["data/invalid/invalid_branches.csv"]
    ACC --> OUTCA["data/cleaned/clean_accounts.csv"]
    ACC --> OUTIA["data/invalid/invalid_accounts.csv"]

    CUST --> REP["Cleaning & Integrity Reports"]
    BR --> REP
    ACC --> REP
    REP --> R2["master_data_validation_report.csv<br/>master_data_processing_summary.csv<br/>referential_integrity_report.csv"]
```

---

## 2. Module Responsibilities & Dependency Graph

```text
member1_master_data/
├── __init__.py              # Package marker
├── config.py                # Paths, DatasetSpec metadata, regexes, domain maps
├── validators.py            # Stateless field & record validators (depends on config)
├── inspect_master_data.py   # Read-only CSV ingestion & inspection reports (depends on config, validators)
├── clean_master_data.py     # Cleaning, FK relationships, reconciliation, CLI (depends on config, validators, inspect_master_data)
├── README.md                # Usage & module quick reference
└── tests/
    └── test_master_data.py  # Isolated tmp_path pytest suite
```

---

## 3. Data Structures & Design Principles

1. **Non-destructive input handling:** `read_csv_safely` opens raw CSV files strictly read-only (`"r"`), falls back across `("utf-8-sig", "utf-8", "cp1252")`, and preserves raw cell values as strings to prevent numeric coercion corruption (such as stripping leading zeros on IDs or appending `.0` to phone numbers).
2. **Ragged & malformed CSV safety:** Rows whose column count differs from the CSV header are counted in `malformed_row_count` and safely padded/sliced so Pandas DataFrame construction and per-column inspection never fail with index errors.
3. **Privacy-safe diagnostics:** Terminal summaries and `data/reports/*.csv` record aggregate counts, column metadata, `source_row_number`, and primary/foreign key identifiers only—never customer names, emails, phone numbers, or balances.
4. **Deterministic order of execution:**
   - Step 1: Inspect all three datasets and produce schema, quality, and duplicate reports.
   - Step 2: Clean Customers (`CustomerLookupInfo`) and Branches (`BranchLookupInfo`).
   - Step 3: Clean Accounts and evaluate `Accounts -> Customers` and `Accounts -> Branches` against the validated lookup sets.
   - Step 4: Partition every input row into either `clean_*.csv` or `invalid_*.csv` so `raw_rows == clean_rows + invalid_rows` is mathematically enforced.
5. **CLI flexibility:** `clean_master_data.py` supports `--inspect-only`, `--clean`, `--dry-run`, and custom `--raw-dir`, `--cleaned-dir`, `--invalid-dir`, `--reports-dir`, and individual `--*-file` overrides.
