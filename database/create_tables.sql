-- Banking Transaction Intelligence - Core Relational Tables
USE Banking_Transaction_System;

CREATE TABLE IF NOT EXISTS Branches (
    branch_id VARCHAR(20) NOT NULL,
    branch_name VARCHAR(120) NOT NULL,
    city VARCHAR(80) NOT NULL,
    state VARCHAR(80) NOT NULL,
    branch_manager VARCHAR(120) NOT NULL,
    PRIMARY KEY (branch_id),
    UNIQUE KEY uk_branches_branch_name (branch_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS Customers (
    customer_id VARCHAR(20) NOT NULL,
    customer_name VARCHAR(120) NOT NULL,
    email VARCHAR(160) NULL,
    phone_number VARCHAR(25) NULL,
    city VARCHAR(80) NOT NULL,
    state VARCHAR(80) NOT NULL,
    registration_date DATE NOT NULL,
    PRIMARY KEY (customer_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS Accounts (
    account_id VARCHAR(20) NOT NULL,
    customer_id VARCHAR(20) NOT NULL,
    account_type VARCHAR(20) NOT NULL,
    branch_name VARCHAR(120) NOT NULL,
    account_open_date DATE NOT NULL,
    account_status VARCHAR(20) NOT NULL,
    available_balance DECIMAL(15, 2) NOT NULL,
    PRIMARY KEY (account_id),
    CONSTRAINT fk_accounts_customer
        FOREIGN KEY (customer_id) REFERENCES Customers (customer_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_accounts_branch
        FOREIGN KEY (branch_name) REFERENCES Branches (branch_name)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_accounts_type
        CHECK (LOWER(account_type) IN ('savings', 'current')),
    CONSTRAINT chk_accounts_status
        CHECK (LOWER(account_status) IN ('active', 'inactive', 'blocked'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS Transactions (
    transaction_id VARCHAR(30) NOT NULL,
    account_id VARCHAR(20) NOT NULL,
    transaction_date DATE NOT NULL,
    transaction_time TIME NOT NULL,
    transaction_type VARCHAR(20) NOT NULL,
    transaction_amount DECIMAL(15, 2) NOT NULL,
    transaction_mode VARCHAR(20) NOT NULL,
    merchant_name VARCHAR(160) NULL,
    transaction_location VARCHAR(100) NULL,
    transaction_status VARCHAR(20) NOT NULL,
    account_status VARCHAR(20) NOT NULL,
    PRIMARY KEY (transaction_id),
    CONSTRAINT fk_transactions_account
        FOREIGN KEY (account_id) REFERENCES Accounts (account_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_transactions_type
        CHECK (LOWER(transaction_type) IN ('debit', 'credit')),
    CONSTRAINT chk_transactions_amount
        CHECK (transaction_amount > 0),
    CONSTRAINT chk_transactions_mode
        CHECK (LOWER(transaction_mode) IN ('upi', 'imps', 'card', 'neft', 'atm')),
    CONSTRAINT chk_transactions_status
        CHECK (LOWER(transaction_status) IN ('success', 'failed', 'pending'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
