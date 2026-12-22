# Database Entity-Relationship (ER) Diagram

## 1. MySQL Schema (`Banking_Transaction_System`)

Defined in [database/schema.sql](../../database/schema.sql), [database/create_tables.sql](../../database/create_tables.sql), and [database/indexes.sql](../../database/indexes.sql).

```mermaid
erDiagram
    Branches {
        VARCHAR_20 branch_id PK "NOT NULL"
        VARCHAR_120 branch_name UK "NOT NULL (Referenced by Accounts)"
        VARCHAR_80 city "NOT NULL"
        VARCHAR_80 state "NOT NULL"
        VARCHAR_120 branch_manager "NOT NULL"
    }

    Customers {
        VARCHAR_20 customer_id PK "NOT NULL"
        VARCHAR_120 customer_name "NOT NULL"
        VARCHAR_160 email "NULL allowed (2 blanks preserved)"
        VARCHAR_25 phone_number "NULL allowed (2 blanks preserved)"
        VARCHAR_80 city "NOT NULL"
        VARCHAR_80 state "NOT NULL"
        DATE registration_date "NOT NULL"
    }

    Accounts {
        VARCHAR_20 account_id PK "NOT NULL"
        VARCHAR_20 customer_id FK "NOT NULL -> Customers.customer_id"
        VARCHAR_20 account_type "CHECK: savings | current"
        VARCHAR_120 branch_name FK "NOT NULL -> Branches.branch_name"
        DATE account_open_date "NOT NULL"
        VARCHAR_20 account_status "CHECK: active | inactive | blocked"
        DECIMAL_15_2 available_balance "NOT NULL (Negative overdraft allowed)"
    }

    Transactions {
        VARCHAR_30 transaction_id PK "NOT NULL"
        VARCHAR_20 account_id FK "NOT NULL -> Accounts.account_id"
        DATE transaction_date "NOT NULL"
        TIME transaction_time "NOT NULL"
        VARCHAR_20 transaction_type "CHECK: debit | credit"
        DECIMAL_15_2 transaction_amount "CHECK: transaction_amount > 0"
        VARCHAR_20 transaction_mode "CHECK: upi | imps | card | neft | atm"
        VARCHAR_160 merchant_name "NULL allowed"
        VARCHAR_100 transaction_location "NULL allowed"
        VARCHAR_20 transaction_status "CHECK: success | failed | pending"
        VARCHAR_20 account_status "NOT NULL"
    }

    Branches ||--o{ Accounts : "branch_name (1:N RESTRICT)"
    Customers ||--o{ Accounts : "customer_id (1:N RESTRICT)"
    Accounts ||--o{ Transactions : "account_id (1:N RESTRICT)"
```

## 2. Integrity Constraints & Index Strategy

- **Foreign Key Protection (`ON DELETE RESTRICT`):** Prevents orphaned transactions or accounts. Rejected records (`ACC00011`, `ACC00021`, `TXN001418`, `TXN000009`) are intentionally kept outside these tables in clean quarantine/invalid CSVs so foreign keys never fail.
- **Check Constraints:** Enforces domain integrity for `account_type`, `account_status`, `transaction_type`, `transaction_mode`, `transaction_status`, and `transaction_amount > 0`.
- **Indexes (`database/indexes.sql`):** Single and composite indexes on `Accounts(customer_id)`, `Accounts(branch_name)`, `Transactions(account_id, transaction_date)`, `Transactions(transaction_status)`, `Transactions(transaction_mode)`, and `Transactions(transaction_location)` speed up all 15 SQL investigation queries.
