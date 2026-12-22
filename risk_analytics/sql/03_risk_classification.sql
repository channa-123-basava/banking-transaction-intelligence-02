
USE Banking_Transaction_System;

CREATE OR REPLACE VIEW m4_risk_classification AS
SELECT
    s.*,

    CASE
        WHEN risk_score >= 80 THEN 'Critical'
        WHEN risk_score >= 60 THEN 'High'
        WHEN risk_score >= 30 THEN 'Medium'
        ELSE 'Low'
    END AS risk_level

FROM m4_risk_scoring s;


-- Risk classification distribution
SELECT
    risk_level,
    COUNT(*) AS transaction_count
FROM m4_risk_classification
GROUP BY risk_level
ORDER BY FIELD(
    risk_level,
    'Low', 'Medium', 'High', 'Critical'
);


-- High-priority investigation records
SELECT
    transaction_id,
    account_id,
    transaction_amount,
    rules_triggered,
    risk_score,
    risk_level
FROM m4_risk_classification
WHERE risk_level IN ('High', 'Critical')
ORDER BY risk_score DESC, transaction_id;
