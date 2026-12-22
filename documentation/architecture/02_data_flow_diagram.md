# Data Flow & Volume Reconciliation Diagram

## 1. Record-Level Flow Across Stages

The diagram below tracks the exact record counts across every stage of the pipeline on the hackathon dataset (`1,503` transactions, `420` accounts, `320` customers, `12` branches).

```mermaid
flowchart LR
    subgraph MASTER["Master Data Flow"]
        RC["customers.csv (320)"] --> CC["clean_customers.csv (320, 2 NULL contact cols)"]
        RB["branches.csv (12)"] --> CB["clean_branches.csv (12)"]
        RA["accounts.csv (420)"] -->|"418 valid FKs"| CA["clean_accounts.csv (418)"]
        RA -->|"2 FK/branch errors"| IA["invalid_master_records.csv (ACC00011, ACC00021)"]
    end

    subgraph TXN["Transaction ETL Flow (1,503 Raw)"]
        RT["transactions.csv (1,503)"] -->|"-2 exact duplicates"| DEDUP["1,501 Deduplicated"]
        DEDUP -->|"-6 incomplete"| VALID["1,495 Complete Checks"]
        VALID -->|"-7 amount/invalid errors"| REV_INV["234 Total Rejected+Review"]
        VALID -->|"-227 inactive/blocked accts"| IB_HELD["inactive_blocked_transactions.csv (227)"]
        VALID -->|"1,261 active-acct clean"| STAGE3["Stage 3 Account-Ref Checks"]
        STAGE3 -->|"-2 TXN000009, -1 TXN001418"| QUAR_OUT["quarantined_transactions.csv (3)"]
        STAGE3 -->|"1,258 MySQL-ready"| FINAL_TXN["cleaned_transactions.csv (1,258)"]
    end

    subgraph DOWN["Analytical Flow"]
        FINAL_TXN --> DB["MySQL Banking_Transaction_System (1,258 rows)"]
        FINAL_TXN --> DET["Detection Engine (28 alerts on accepted stream)"]
        IB_HELD --> DET
        DET -->|"Total 255 flagged tx / 76 accounts"| PBI["Power BI Star Schema + 14 CSV Marts"]
    end
```

## 2. Conservation of Records Formula

- **Customers:** `320 raw = 320 clean + 0 invalid`
- **Branches:** `12 raw = 12 clean + 0 invalid`
- **Accounts:** `420 raw = 418 clean + 2 invalid`
- **Transactions (Stage 1 -> Stage 2):** `1,503 raw = 2 exact_duplicates + 6 incomplete + 234 invalid_and_inactive_review + 1,261 clean_pre_final`
- **Transactions (Stage 2 -> Stage 3):** `1,261 clean_pre_final = 3 quarantined + 1,258 final_accepted`
- **Detection Evaluation Scope:** `1,258 FINAL_ACCEPTED + 227 ETL_INACTIVE_BLOCKED_REVIEW = 1,485 evaluated transactions -> 255 flagged records (28 + 227)`

Detailed reconciliation tables live in [dataset_reconciliation_report.md](../../reports/dataset_reconciliation_report.md).
