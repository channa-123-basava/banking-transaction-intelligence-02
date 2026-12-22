CREATE DATABASE IF NOT EXISTS Banking_Transaction_System;

USE Banking_Transaction_System;


CREATE TABLE IF NOT EXISTS Customers (
    customer_id VARCHAR(64) PRIMARY KEY,
    customer_name VARCHAR(150),
    email VARCHAR(180),
    phone_number VARCHAR(32),
    city VARCHAR(100),
    state VARCHAR(100),
    registration_date DATE
);


CREATE TABLE IF NOT EXISTS Branches (
    branch_id VARCHAR(64) PRIMARY KEY,
    branch_name VARCHAR(120) UNIQUE NOT NULL,
    city VARCHAR(100),
    state VARCHAR(100),
    branch_manager VARCHAR(150)
);


CREATE TABLE IF NOT EXISTS Accounts (
    account_id VARCHAR(64) PRIMARY KEY,
    customer_id VARCHAR(64) NOT NULL,
    account_type VARCHAR(16) NOT NULL CHECK(account_type IN ('savings', 'current')),
    branch_name VARCHAR(120) NOT NULL,
    account_open_date DATE,
    account_status VARCHAR(16) NOT NULL CHECK(account_status IN ('active', 'inactive', 'blocked')),
    available_balance DECIMAL(15, 2),
    FOREIGN KEY(customer_id) REFERENCES Customers(customer_id),
    FOREIGN KEY(branch_name) REFERENCES Branches(branch_name)
);


CREATE TABLE IF NOT EXISTS Transactions (
    transaction_id VARCHAR(64) PRIMARY KEY,
    account_id VARCHAR(64) NOT NULL,
    transaction_date DATE NOT NULL,
    transaction_time TIME NOT NULL,
    transaction_type VARCHAR(10) NOT NULL CHECK(transaction_type IN ('credit', 'debit')),
    transaction_amount DECIMAL(15, 2) NOT NULL CHECK(transaction_amount>0),
    transaction_mode VARCHAR(12) NOT NULL CHECK(transaction_mode IN ('upi', 'atm', 'neft', 'imps', 'card')),
    merchant_name VARCHAR(150),
    transaction_location VARCHAR(120),
    transaction_status VARCHAR(10) NOT NULL CHECK(transaction_status IN ('success', 'pending', 'failed')),
    FOREIGN KEY(account_id) REFERENCES Accounts(account_id)
);
