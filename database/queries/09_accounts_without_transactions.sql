-- Q09: Accounts without any transactions
USE Banking_Transaction_System;
SELECT
    a.account_id,
    a.customer_id,
    a.account_type,
    a.branch_name,
    a.account_status,
    a.available_balance
FROM Accounts a
LEFT JOIN Transactions t ON a.account_id = t.account_id
WHERE t.transaction_id IS NULL
ORDER BY a.account_id ASC;
