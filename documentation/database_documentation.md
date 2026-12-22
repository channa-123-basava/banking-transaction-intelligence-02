# Database Documentation (`Banking_Transaction_System`)

## 1. Schema Design (`database/`)

1. **`Branches`** (`branch_id` PK, `branch_name` UK, `city`, `state`, `branch_manager`) — `12` clean records.
2. **`Customers`** (`customer_id` PK, `customer_name`, `email NULL`, `phone_number NULL`, `city`, `state`, `registration_date`) — `320` clean records (`2` blank emails/phones stored as SQL `NULL`).
3. **`Accounts`** (`account_id` PK, `customer_id` FK -> `Customers`, `branch_name` FK -> `Branches`, `account_type CHECK (savings|current)`, `account_open_date`, `account_status CHECK (active|inactive|blocked)`, `available_balance DECIMAL(15,2)`) — `418` clean records (negative overdraft balances permitted).
4. **`Transactions`** (`transaction_id` PK, `account_id` FK -> `Accounts`, `transaction_date`, `transaction_time`, `transaction_type CHECK (debit|credit)`, `transaction_amount > 0`, `transaction_mode CHECK (upi|imps|card|neft|atm)`, `merchant_name NULL`, `transaction_location NULL`, `transaction_status CHECK (success|failed|pending)`, `account_status`) — `1,258` accepted records only (quarantined rows `TXN000009` & `TXN001418` excluded).

## 2. Indexes & 15 Analytical SQL Queries

Defined in [database/indexes.sql](../database/indexes.sql) and [database/queries/](../database/queries/) (`01_total_transactions_per_account.sql` .. `15_accounts_activity_increased_mom.sql`). Loaded idempotently via `INSERT ... ON DUPLICATE KEY UPDATE` in [database/seed_or_load_data.py](../database/seed_or_load_data.py). See [architecture/03_database_er_diagram.md](architecture/03_database_er_diagram.md) for the full ER diagram.
