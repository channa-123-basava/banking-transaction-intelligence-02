
USE Banking_Transaction_System;

CREATE OR REPLACE VIEW m4_risk_scoring AS
SELECT
    s.*,

    (R01 + R02 + R03 + R04 +
     R05 + R06 + R07 + R08) AS rules_triggered,

    CASE
        WHEN (R01 + R02 + R03 + R04 +
              R05 + R06 + R07 + R08) > 0
        THEN 1
        ELSE 0
    END AS suspicious_flag,

    LEAST(
        100,
        (R01 * 30) +
        (R02 * 50) +
        (R03 * 30) +
        (R04 * 10) +
        (R05 * 30) +
        (R06 * 25) +
        (R07 * 30) +
        (R08 * 40)
    ) AS risk_score

FROM m4_suspicious_activity s;


-- Validate risk scores
SELECT
    COUNT(*) AS total_transactions,
    MIN(risk_score) AS minimum_score,
    MAX(risk_score) AS maximum_score,
    ROUND(AVG(risk_score), 2) AS average_score,
    SUM(suspicious_flag) AS suspicious_transactions
FROM m4_risk_scoring;


-- Risk score distribution
SELECT
    risk_score,
    COUNT(*) AS transaction_count
FROM m4_risk_scoring
GROUP BY risk_score
ORDER BY risk_score;
