-- Q05: Transaction activity by payment mode
USE Banking_Transaction_System;
SELECT
    LOWER(transaction_mode) AS payment_mode,
    COUNT(*) AS transaction_count,
    ROUND(SUM(transaction_amount), 2) AS total_amount,
    ROUND(AVG(transaction_amount), 2) AS avg_amount,
    SUM(CASE WHEN LOWER(transaction_status) = 'failed' THEN 1 ELSE 0 END) AS failed_count
FROM Transactions
GROUP BY LOWER(transaction_mode)
ORDER BY transaction_count DESC;
