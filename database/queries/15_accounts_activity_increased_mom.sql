-- Q15: Accounts whose activity increased compared with the previous month
USE Banking_Transaction_System;
WITH monthly_acct AS (
    SELECT
        account_id,
        DATE_FORMAT(transaction_date, '%Y-%m') AS tx_month,
        COUNT(*) AS tx_count,
        ROUND(SUM(transaction_amount), 2) AS tx_amount
    FROM Transactions
    GROUP BY account_id, DATE_FORMAT(transaction_date, '%Y-%m')
),
with_prev AS (
    SELECT
        account_id,
        tx_month,
        tx_count,
        tx_amount,
        LAG(tx_count) OVER (PARTITION BY account_id ORDER BY tx_month) AS prev_month_count,
        LAG(tx_amount) OVER (PARTITION BY account_id ORDER BY tx_month) AS prev_month_amount
    FROM monthly_acct
)
SELECT
    account_id,
    tx_month,
    prev_month_count,
    tx_count AS current_month_count,
    (tx_count - prev_month_count) AS count_increase,
    prev_month_amount,
    tx_amount AS current_month_amount
FROM with_prev
WHERE prev_month_count IS NOT NULL
  AND tx_count > prev_month_count
ORDER BY count_increase DESC, account_id ASC, tx_month ASC;
