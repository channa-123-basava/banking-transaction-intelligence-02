-- Q11: Monthly transaction trends
USE Banking_Transaction_System;
SELECT
    DATE_FORMAT(transaction_date, '%Y-%m') AS year_month_label,
    COUNT(*) AS transaction_count,
    ROUND(SUM(CASE WHEN LOWER(transaction_type) = 'debit' THEN transaction_amount ELSE 0 END), 2) AS debit_amount,
    ROUND(SUM(CASE WHEN LOWER(transaction_type) = 'credit' THEN transaction_amount ELSE 0 END), 2) AS credit_amount,
    SUM(CASE WHEN LOWER(transaction_status) = 'failed' THEN 1 ELSE 0 END) AS failed_count
FROM Transactions
GROUP BY DATE_FORMAT(transaction_date, '%Y-%m')
ORDER BY year_month_label ASC;
