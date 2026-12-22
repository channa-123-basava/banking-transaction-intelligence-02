-- Q01: Total transactions performed by each account
USE Banking_Transaction_System;
SELECT
    a.account_id,
    a.customer_id,
    a.branch_name,
    a.account_status,
    COUNT(t.transaction_id) AS total_transactions,
    COALESCE(SUM(t.transaction_amount), 0.00) AS total_amount
FROM Accounts a
LEFT JOIN Transactions t ON a.account_id = t.account_id
GROUP BY a.account_id, a.customer_id, a.branch_name, a.account_status
ORDER BY total_transactions DESC, a.account_id ASC;
