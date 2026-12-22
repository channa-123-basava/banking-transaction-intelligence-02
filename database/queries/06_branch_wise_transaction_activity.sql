-- Q06: Branch-wise transaction activity
USE Banking_Transaction_System;
SELECT
    b.branch_id,
    b.branch_name,
    b.city,
    b.state,
    COUNT(DISTINCT a.account_id) AS active_or_total_accounts,
    COUNT(t.transaction_id) AS total_transactions,
    ROUND(COALESCE(SUM(t.transaction_amount), 0.00), 2) AS total_amount
FROM Branches b
LEFT JOIN Accounts a ON b.branch_name = a.branch_name
LEFT JOIN Transactions t ON a.account_id = t.account_id
GROUP BY b.branch_id, b.branch_name, b.city, b.state
ORDER BY total_transactions DESC, b.branch_id ASC;
