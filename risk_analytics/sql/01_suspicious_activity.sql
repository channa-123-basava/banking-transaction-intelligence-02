
USE Banking_Transaction_System;

-- Combine transaction and account information
CREATE OR REPLACE VIEW m4_transaction_base AS
SELECT
    t.*,
    a.account_status,
    a.customer_id,
    a.branch_name,
    TIMESTAMP(
        t.transaction_date,
        t.transaction_time
    ) AS transaction_datetime
FROM Transactions t
JOIN Accounts a
    ON t.account_id = a.account_id;


-- Calculate information from previous transactions
CREATE OR REPLACE VIEW m4_transaction_history AS
SELECT
    c.transaction_id,

    -- Previous transactions within 10 minutes
    COUNT(CASE
        WHEN p.transaction_datetime >=
             DATE_SUB(c.transaction_datetime, INTERVAL 10 MINUTE)
        THEN 1
    END) AS recent_transactions,

    -- Previous failed transactions within 24 hours
    COUNT(CASE
        WHEN p.transaction_status = 'failed'
         AND p.transaction_datetime >=
             DATE_SUB(c.transaction_datetime, INTERVAL 24 HOUR)
        THEN 1
    END) AS recent_failures,

    -- Previous successful debit transaction count
    COUNT(CASE
        WHEN p.transaction_type = 'debit'
         AND p.transaction_status = 'success'
        THEN 1
    END) AS previous_debit_count,

    -- Total previous successful debit amount
    SUM(CASE
        WHEN p.transaction_type = 'debit'
         AND p.transaction_status = 'success'
        THEN p.transaction_amount
        ELSE 0
    END) AS previous_debit_amount,

    -- Different location within 30 minutes
    COUNT(CASE
        WHEN p.transaction_datetime >=
             DATE_SUB(c.transaction_datetime, INTERVAL 30 MINUTE)
         AND BINARY LOWER(TRIM(p.transaction_location)) <>
             BINARY LOWER(TRIM(c.transaction_location))
        THEN 1
    END) AS different_locations

FROM m4_transaction_base c

LEFT JOIN m4_transaction_base p
    ON c.account_id = p.account_id
    AND (
        p.transaction_datetime < c.transaction_datetime
        OR (
            p.transaction_datetime = c.transaction_datetime
            AND BINARY p.transaction_id < BINARY c.transaction_id
        )
    )

GROUP BY c.transaction_id;


-- Apply all eight suspicious activity rules
CREATE OR REPLACE VIEW m4_suspicious_activity AS
SELECT
    t.*,

    -- R01: High-value transaction
    CASE
        WHEN transaction_amount > 15000
         AND transaction_amount <= 50000
        THEN 1 ELSE 0
    END AS R01,

    -- R02: Extreme-value transaction
    CASE
        WHEN transaction_amount > 50000
        THEN 1 ELSE 0
    END AS R02,

    -- R03: Three or more transactions in 10 minutes
    CASE
        WHEN h.recent_transactions >= 2
        THEN 1 ELSE 0
    END AS R03,

    -- R04: Late-night transaction
    CASE
        WHEN HOUR(transaction_time) < 5
        THEN 1 ELSE 0
    END AS R04,

    -- R05: Three or more failures in 24 hours
    CASE
        WHEN transaction_status = 'failed'
         AND h.recent_failures >= 2
        THEN 1 ELSE 0
    END AS R05,

    -- R06: Unusual spending based on prior debit history
    CASE
        WHEN transaction_type = 'debit'
         AND h.previous_debit_count >= 3
         AND transaction_amount * h.previous_debit_count
             > 3 * h.previous_debit_amount
        THEN 1 ELSE 0
    END AS R06,

    -- R07: Geographic anomaly
    CASE
        WHEN h.different_locations >= 1
        THEN 1 ELSE 0
    END AS R07,

    -- R08: Restricted account activity
    CASE
        WHEN account_status IN ('blocked', 'inactive')
        THEN 1 ELSE 0
    END AS R08

FROM m4_transaction_base t
JOIN m4_transaction_history h
    ON t.transaction_id = h.transaction_id;


-- Validate detection rule counts
SELECT
    COUNT(*) AS total_transactions,
    SUM(R01) AS R01,
    SUM(R02) AS R02,
    SUM(R03) AS R03,
    SUM(R04) AS R04,
    SUM(R05) AS R05,
    SUM(R06) AS R06,
    SUM(R07) AS R07,
    SUM(R08) AS R08
FROM m4_suspicious_activity;
