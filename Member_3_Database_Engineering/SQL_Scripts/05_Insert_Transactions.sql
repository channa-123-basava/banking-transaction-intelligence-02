USE Banking_Transaction_System;

-- MySQL client, run from the repository root on empty tables only.
-- Use the project CSVs instead of embedding customer or transaction values.
LOAD DATA LOCAL INFILE 'output/final_handover/final_transactions.csv'
INTO TABLE Transactions
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(transaction_id, account_id, transaction_date, transaction_time, transaction_type, transaction_amount, transaction_mode, merchant_name, transaction_location, transaction_status, @source_account_status);
SHOW WARNINGS;
SELECT COUNT(*) AS loaded_rows FROM Transactions;
