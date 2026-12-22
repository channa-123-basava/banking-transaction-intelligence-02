-- Q13: Transactions across different locations
USE Banking_Transaction_System;
SELECT
    transaction_location,
    COUNT(*) AS transaction_count,
    COUNT(DISTINCT account_id) AS distinct_accounts,
    ROUND(SUM(transaction_amount), 2) AS total_amount,
    SUM(CASE WHEN LOWER(transaction_status) = 'failed' THEN 1 ELSE 0 END) AS failed_count
FROM Transactions
GROUP BY transaction_location
ORDER BY transaction_count DESC;
