USE Banking_Transaction_System;

-- Q01 Account Transactions
SELECT a.account_id,
       count(t.transaction_id) total_transactions
FROM Accounts a
LEFT JOIN Transactions t USING(account_id)
GROUP BY a.account_id
ORDER BY 2 DESC,
         1;

-- Q02 Top 10 Accounts
SELECT account_id,
       count(*) total_transactions
FROM Transactions
GROUP BY account_id
ORDER BY 2 DESC,
         1
LIMIT 10;

-- Q03 Customer Debit
SELECT c.customer_id,
       c.customer_name,
       coalesce(sum(t.transaction_amount), 0) total_debit
FROM Customers c
LEFT JOIN Accounts a USING(customer_id)
LEFT JOIN Transactions t ON a.account_id=t.account_id
AND t.transaction_type='debit'
AND transaction_status='success'
GROUP BY c.customer_id,
         c.customer_name
ORDER BY 3 DESC,
         1;

-- Q04 Customer Credit
SELECT c.customer_id,
       c.customer_name,
       coalesce(sum(t.transaction_amount), 0) total_credit
FROM Customers c
LEFT JOIN Accounts a USING(customer_id)
LEFT JOIN Transactions t ON a.account_id=t.account_id
AND t.transaction_type='credit'
AND transaction_status='success'
GROUP BY c.customer_id,
         c.customer_name
ORDER BY 3 DESC,
         1;

-- Q05 Payment Mode
SELECT transaction_mode,
       count(*) total_transactions,
       sum(CASE
               WHEN transaction_status='success' THEN transaction_amount
               ELSE 0
           END) successful_amount
FROM Transactions
GROUP BY 1
ORDER BY 2 DESC;

-- Q06 Branch Activity
SELECT branch_id,
       branch_name,
       b.city,
       count(transaction_id) total_transactions,
       sum(CASE
               WHEN transaction_status='success' THEN transaction_amount
               ELSE 0
           END) successful_amount
FROM Branches b
LEFT JOIN Accounts USING(branch_name)
LEFT JOIN Transactions USING(account_id)
GROUP BY 1,
         2,
         3
ORDER BY 4 DESC,
         1;

-- Q07 Failed Transactions
SELECT account_id,
       count(*) failed_transactions,
       sum(transaction_amount) failed_attempt_amount
FROM Transactions
WHERE transaction_status='failed'
GROUP BY 1
ORDER BY 2 DESC,
         1;

-- Q08 High Daily Debit
SELECT account_id,
       transaction_date,
       sum(transaction_amount) daily_debit
FROM Transactions
WHERE transaction_type='debit'
  AND transaction_status='success'
GROUP BY 1,
         2
HAVING sum(transaction_amount)>100000
ORDER BY 3 DESC;

-- Q09 No Transactions
SELECT account_id,
       customer_id,
       account_type,
       account_status,
       branch_name
FROM Accounts
LEFT JOIN Transactions USING(account_id)
WHERE transaction_id IS NULL
ORDER BY 1;

-- Q10 Daily Trends
SELECT transaction_date,
       count(*) total_transactions,
       sum(transaction_status='success') successful_transactions,
       sum(transaction_status='failed') failed_transactions,
       sum(transaction_status='pending') pending_transactions,
       sum(CASE
               WHEN transaction_status='success' THEN transaction_amount
               ELSE 0
           END) successful_amount
FROM Transactions
GROUP BY 1
ORDER BY 1;

-- Q11 Monthly Trends
SELECT substr(transaction_date, 1, 7) transaction_month,
       count(*) total_transactions,
       sum(transaction_status='success') successful_transactions,
       sum(transaction_status='failed') failed_transactions,
       sum(transaction_status='pending') pending_transactions,
       sum(CASE
               WHEN transaction_status='success' THEN transaction_amount
               ELSE 0
           END) successful_amount
FROM Transactions
GROUP BY 1
ORDER BY 1;

-- Q12 Customer Activity
SELECT customer_id,
       customer_name,
       count(*) total_transactions,
       dense_rank() over(
                         ORDER BY count(*) DESC) activity_rank
FROM Customers
JOIN Accounts USING(customer_id)
JOIN Transactions USING(account_id)
GROUP BY 1,
         2
ORDER BY 4,
         1;

-- Q13 Multiple Locations
SELECT account_id,
       count(DISTINCT transaction_location) location_count,
       count(*) total_transactions,
       group_concat(DISTINCT transaction_location
                    ORDER BY transaction_location separator ', ') transaction_locations
FROM Transactions
GROUP BY 1
HAVING count(DISTINCT transaction_location)>1
ORDER BY 2 DESC,
         1;

-- Q14 Repeated Failures
SELECT account_id,
       count(*) failed_attempts,
       sum(transaction_amount) failed_attempt_amount,
       min(transaction_date) first_failure_date,
       max(transaction_date) last_failure_date
FROM Transactions
WHERE transaction_status='failed'
GROUP BY 1
HAVING count(*)>=2
ORDER BY 2 DESC,
         1;

-- Q15 Monthly Growth
WITH m AS
  (SELECT account_id,
          DATE_FORMAT(transaction_date, '%Y-%m-01') d,
          count(*) n
   FROM Transactions
   GROUP BY 1,
            2)
SELECT a.account_id,
       a.d current_month,
       a.n current_month_transactions,
       b.n previous_month_transactions,
       a.n-b.n transaction_increase,
       round(100.0*(a.n-b.n)/b.n, 2) growth_percentage
FROM m a
JOIN m b ON a.account_id=b.account_id
AND a.d=DATE_ADD(b.d,INTERVAL 1 MONTH)
WHERE a.n>b.n
ORDER BY 5 DESC,
         1,
         2;
