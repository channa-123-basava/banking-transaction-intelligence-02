-- Q08: Accounts with unusually high daily debit amounts (>= 3x account historical daily debit average)
USE Banking_Transaction_System;
WITH daily_debits AS (
    SELECT
        account_id,
        transaction_date,
        COUNT(*) AS daily_debit_count,
        SUM(transaction_amount) AS daily_debit_total
    FROM Transactions
    WHERE LOWER(transaction_type) = 'debit'
    GROUP BY account_id, transaction_date
),
acct_stats AS (
    SELECT
        account_id,
        COUNT(*) AS active_debit_days,
        AVG(daily_debit_total) AS avg_daily_debit
    FROM daily_debits
    GROUP BY account_id
)
SELECT
    d.account_id,
    d.transaction_date,
    d.daily_debit_count,
    ROUND(d.daily_debit_total, 2) AS daily_debit_total,
    ROUND(s.avg_daily_debit, 2) AS avg_daily_debit,
    ROUND(d.daily_debit_total / NULLIF(s.avg_daily_debit, 0), 2) AS spike_ratio
FROM daily_debits d
JOIN acct_stats s ON d.account_id = s.account_id
WHERE s.active_debit_days >= 2
  AND d.daily_debit_total >= 3 * s.avg_daily_debit
  AND d.daily_debit_total >= 10000
ORDER BY spike_ratio DESC, d.daily_debit_total DESC;
