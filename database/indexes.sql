-- Banking Transaction Intelligence - Query & Investigation Indexes
USE Banking_Transaction_System;

CREATE INDEX idx_customers_city_state ON Customers (city, state);
CREATE INDEX idx_accounts_customer_id ON Accounts (customer_id);
CREATE INDEX idx_accounts_branch_name ON Accounts (branch_name);
CREATE INDEX idx_accounts_status ON Accounts (account_status);
CREATE INDEX idx_tx_account_id ON Transactions (account_id);
CREATE INDEX idx_tx_date_time ON Transactions (transaction_date, transaction_time);
CREATE INDEX idx_tx_type_status ON Transactions (transaction_type, transaction_status);
CREATE INDEX idx_tx_mode ON Transactions (transaction_mode);
CREATE INDEX idx_tx_location ON Transactions (transaction_location);
CREATE INDEX idx_tx_amount ON Transactions (transaction_amount);
