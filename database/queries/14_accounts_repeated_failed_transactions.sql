-- Q14: Accounts with repeated failed transactions (>= 2 failures)
USE Banking_Transaction_System;
SELECT
    t.account_id,
    a.customer_id,
    a.branch_name,
    COUNT(*) AS failed_tx_count,
    MIN(CONCAT(t.transaction_date, ' ', t.transaction_time)) AS first_failed_at,
    MAX(CONCAT(t.transaction_date, ' ', t.transaction_time)) AS last_failed_at
FROM Transactions t
JOIN Accounts a ON t.account_id = a.account_id
WHERE LOWER(t.transaction_status) = 'failed'
GROUP BY t.account_id, a.customer_id, a.branch_name
HAVING COUNT(*) >= 2
ORDER BY failed_tx_count DESC, t.account_id ASC;
