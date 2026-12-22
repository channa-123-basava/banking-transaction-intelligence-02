USE Banking_Transaction_System;

-- MySQL client, run from the repository root on empty tables only.
-- Use the project CSVs instead of embedding customer or transaction values.
LOAD DATA LOCAL INFILE 'output/final_handover/clean_accounts.csv'
INTO TABLE Accounts
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(account_id, customer_id, account_type, branch_name, account_open_date, account_status, @last_value) SET available_balance=TRIM(TRAILING CHAR(13) FROM @last_value);
SHOW WARNINGS;
SELECT COUNT(*) AS loaded_rows FROM Accounts;
