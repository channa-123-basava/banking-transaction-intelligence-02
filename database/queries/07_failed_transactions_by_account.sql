-- Q07: Failed transactions by account
USE Banking_Transaction_System;
SELECT
    t.account_id,
    a.customer_id,
    a.branch_name,
    COUNT(*) AS failed_tx_count,
    ROUND(SUM(t.transaction_amount), 2) AS failed_total_amount
FROM Transactions t
JOIN Accounts a ON t.account_id = a.account_id
WHERE LOWER(t.transaction_status) = 'failed'
GROUP BY t.account_id, a.customer_id, a.branch_name
ORDER BY failed_tx_count DESC, failed_total_amount DESC;
