-- Q03: Total debit amount per customer
USE Banking_Transaction_System;
SELECT
    c.customer_id,
    c.city,
    c.state,
    COUNT(t.transaction_id) AS debit_tx_count,
    ROUND(COALESCE(SUM(t.transaction_amount), 0.00), 2) AS total_debit_amount
FROM Customers c
JOIN Accounts a ON c.customer_id = a.customer_id
JOIN Transactions t ON a.account_id = t.account_id
WHERE LOWER(t.transaction_type) = 'debit'
GROUP BY c.customer_id, c.city, c.state
ORDER BY total_debit_amount DESC, c.customer_id ASC;
