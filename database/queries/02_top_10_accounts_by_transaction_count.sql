-- Q02: Top 10 accounts by transaction count
USE Banking_Transaction_System;
SELECT
    t.account_id,
    a.customer_id,
    a.branch_name,
    COUNT(*) AS transaction_count,
    ROUND(SUM(t.transaction_amount), 2) AS total_transaction_amount
FROM Transactions t
JOIN Accounts a ON t.account_id = a.account_id
GROUP BY t.account_id, a.customer_id, a.branch_name
ORDER BY transaction_count DESC, total_transaction_amount DESC
LIMIT 10;
