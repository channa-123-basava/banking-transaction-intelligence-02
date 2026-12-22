-- Q12: Customers with highest transaction activity
USE Banking_Transaction_System;
SELECT
    c.customer_id,
    c.city,
    c.state,
    COUNT(DISTINCT a.account_id) AS account_count,
    COUNT(t.transaction_id) AS total_transactions,
    ROUND(SUM(t.transaction_amount), 2) AS total_volume
FROM Customers c
JOIN Accounts a ON c.customer_id = a.customer_id
JOIN Transactions t ON a.account_id = t.account_id
GROUP BY c.customer_id, c.city, c.state
ORDER BY total_transactions DESC, total_volume DESC
LIMIT 20;
