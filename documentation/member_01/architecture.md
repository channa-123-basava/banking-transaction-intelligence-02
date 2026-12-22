# Member 01 Individual Architecture

## 1. Component Workflow Diagram

```mermaid
flowchart TD
    RAW_B["Data/Raw/branches.csv (12)"] --> INSP["inspect_all_datasets()"]
    RAW_C["Data/Raw/customers.csv (320)"] --> INSP
    RAW_A["Data/Raw/accounts.csv (420)"] --> INSP
    INSP --> QUAL["master_data_quality_report.csv"]

    RAW_B --> VAL_B["validate_branch_record() -> 12 Clean Branches"]
    RAW_C --> VAL_C["_validate_customer_preserve_nullable_contacts() -> 320 Clean (2 NULL Contacts)"]
    RAW_A --> VAL_A["validate_account_record() + FK Checks"]
    VAL_B -->|"valid_branch_names (12)"| VAL_A
    VAL_C -->|"valid_customer_ids (320)"| VAL_A

    VAL_A -->|"418 Valid Accounts (ACC00016 overdraft kept)"| CA["reports/mission_01/clean_accounts.csv"]
    VAL_A -->|"2 FK/Branch Errors (ACC00011, ACC00021)"| INV["reports/mission_01/invalid_master_records.csv"]
    CA --> PARITY["Compare Primary Keys vs final_handover/"]
    VAL_B --> M2["Member 2 Transaction ETL & Member 3 MySQL Loader"]
    VAL_C --> M2
    CA --> M2
```

## 2. Role in Complete System

Member 01 acts as the **Master Data Gatekeeper**: no customer, branch, or account flows into `Banking_Transaction_System` unless it passes deterministic validation and parent-child key checks.
