-- Q10: Daily transaction trends
USE Banking_Transaction_System;
SELECT
    transaction_date,
    COUNT(*) AS transaction_count,
    ROUND(SUM(CASE WHEN LOWER(transaction_type) = 'debit' THEN transaction_amount ELSE 0 END), 2) AS debit_amount,
    ROUND(SUM(CASE WHEN LOWER(transaction_type) = 'credit' THEN transaction_amount ELSE 0 END), 2) AS credit_amount,
    SUM(CASE WHEN LOWER(transaction_status) = 'failed' THEN 1 ELSE 0 END) AS failed_count
FROM Transactions
GROUP BY transaction_date
ORDER BY transaction_date ASC;
