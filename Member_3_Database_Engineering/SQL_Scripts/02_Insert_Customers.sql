USE Banking_Transaction_System;

-- MySQL client, run from the repository root on empty tables only.
-- Use the project CSVs instead of embedding customer or transaction values.
LOAD DATA LOCAL INFILE 'output/final_handover/clean_customers.csv'
INTO TABLE Customers
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(customer_id, customer_name, @email, @phone_number, city, state, @last_value) SET email=NULLIF(@email,''), phone_number=NULLIF(@phone_number,''), registration_date=TRIM(TRAILING CHAR(13) FROM @last_value);
SHOW WARNINGS;
SELECT COUNT(*) AS loaded_rows FROM Customers;
