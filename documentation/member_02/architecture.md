# Member 02 Individual Architecture

```mermaid
flowchart TD
    RAW["Data/Raw/transactions.csv (1,503)"] --> DEDUP["Stage 1: Exact Row Deduplication (-2 -> 1,501)"]
    M1_CA["Member 1 clean_accounts.csv (418)"] --> VAL["Stage 2: Attribute, Amount & Account Status Validation"]
    DEDUP --> VAL

    VAL -->|"6 Incomplete"| INC["invalid_transactions.csv (6 incomplete + 2 exact dupes + 234 review/invalid)"]
    VAL -->|"7 Invalid Amount/Attr"| INC
    VAL -->|"227 Inactive/Blocked Accts"| IB["inactive_blocked_transactions.csv (Held for Member 4 Rule R06)"]
    VAL -->|"1,261 Pre-Final Clean"| STG3["Stage 3: Conflicting TXN ID & Rejected Account Checks"]

    STG3 -->|"2x TXN000009 + 1x TXN001418"| QUAR["quarantined_transactions.csv (3)"]
    STG3 -->|"1,258 MySQL-Ready"| CLEAN["cleaned_transactions.csv (1,258 -> Member 3 & 4)"]
    CLEAN --> CKPT["etl_run_checkpoint.json + etl_processing_summary.csv"]
```

Member 02 bridges raw transaction noise and strict relational integrity, guaranteeing that every single input record (`1,503`) is accounted for (`reconciliation_passed=True`).
