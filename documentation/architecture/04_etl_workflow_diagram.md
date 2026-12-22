# Transaction ETL & Restartability Workflow Diagram

## 1. Multi-Stage ETL Logic (`src/member_02_transaction_etl/transaction_etl.py`)

```mermaid
flowchart TD
    START["Load Raw Transactions (1,503 rows) + Master Outputs"] --> CHECK_PK["Duplicate Transaction ID Check"]
    CHECK_PK -->|"Exact Duplicate Rows (2)"| REM_EXACT["Log & Remove Exact Row Clones -> 1,501"]
    CHECK_PK -->|"Conflicting Same transaction_id Amount (TXN000009 x2)"| FLAG_CONFLICT["Mark Conflicting Duplicate"]
    REM_EXACT --> COMP["Completeness & Schema Validation"]
    COMP -->|"Missing Required Fields (6)"| OUT_INC["Add to invalid_transactions.csv (incomplete)"]
    COMP -->|"1,495 Complete"| AMT["Amount, Type, Mode, Date & Status Validation"]
    AMT -->|"Zero or Negative Unverified Amount (TXN000101..103)"| REV_NEG["Inspect Reversal/Refund Note; Flag Invalid Amount"]
    AMT --> FK_ACCT["Account Reference & Account Status Check"]
    FK_ACCT -->|"Missing/Invalid Account FK (TXN001418 -> ACC00011)"| QUAR_NODE["quarantined_transactions.csv (3 rows total)"]
    FLAG_CONFLICT --> QUAR_NODE
    FK_ACCT -->|"Account Status = Inactive / Blocked (227)"| IB_NODE["inactive_blocked_transactions.csv (Preserved for R06)"]
    FK_ACCT -->|"Valid Active Account & Valid Attributes (1,258)"| CLEAN_OUT["cleaned_transactions.csv (1,258 Ready for MySQL)"]
    CLEAN_OUT --> CKPT["Write Checkpoint (etl_run_checkpoint.json) & Summary CSVs"]
```

## 2. Negative Amount Investigation & Idempotency Rules

1. **Negative / Zero Amount Triage:** Rather than dropping blindly, `transaction_etl.py` checks description/refund/reversal markers (`is_refund_or_reversal_flag`). On the hackathon dataset, `TXN000101` (`-1250.0`), `TXN000102` (`-500.0`), and `TXN000103` (`0.0`) have non-positive amounts without refund evidence and belong to invalid-classified rows; all rejected rows carry explicit `rejection_reason` values.
2. **Quarantine Rule:** `TXN000009` appears twice with conflicting amounts (`2950.0` vs `4500.0`) and `TXN001418` references `ACC00011` (`CUST9999` missing). All `3` rows remain quarantined — never loaded into MySQL.
3. **Restartability:** Input file SHA-256 hashes and output counts are recorded in `etl_run_checkpoint.json`, while MySQL loading uses `INSERT ... ON DUPLICATE KEY UPDATE` so re-running ETL or database seeding never creates duplicate rows.
