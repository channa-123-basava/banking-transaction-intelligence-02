USE Banking_Transaction_System;

SELECT 'Duplicate transaction IDs' AS validation_check, COUNT(*)-COUNT(DISTINCT transaction_id) AS error_count FROM Transactions
UNION ALL SELECT 'Missing accounts',COUNT(*) FROM Transactions t LEFT JOIN Accounts a USING(account_id) WHERE a.account_id IS NULL
UNION ALL SELECT 'Missing customers',COUNT(*) FROM Accounts a LEFT JOIN Customers c USING(customer_id) WHERE c.customer_id IS NULL
UNION ALL SELECT 'Missing branches',COUNT(*) FROM Accounts a LEFT JOIN Branches b USING(branch_name) WHERE b.branch_id IS NULL
UNION ALL SELECT 'Invalid amounts',COUNT(*) FROM Transactions WHERE transaction_amount<=0 OR transaction_amount IS NULL;
