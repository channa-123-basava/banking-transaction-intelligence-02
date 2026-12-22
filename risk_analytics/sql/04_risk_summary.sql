
USE Banking_Transaction_System;

-- Overall risk analytics summary
SELECT
    COUNT(*) AS total_transactions,
    SUM(suspicious_flag) AS suspicious_transactions,
    COUNT(*) - SUM(suspicious_flag) AS unflagged_transactions,

    ROUND(
        SUM(suspicious_flag) * 100.0 / COUNT(*), 2
    ) AS suspicious_percentage,

    SUM(risk_level = 'Low') AS low_risk,
    SUM(risk_level = 'Medium') AS medium_risk,
    SUM(risk_level = 'High') AS high_risk,
    SUM(risk_level = 'Critical') AS critical_risk,

    SUM(
        risk_level IN ('High', 'Critical')
    ) AS high_priority_transactions,

    ROUND(AVG(risk_score), 2) AS average_risk_score

FROM m4_risk_classification;


-- Individual detection rule summary
SELECT 'R01' AS rule_id, SUM(R01) AS detected
FROM m4_risk_classification
UNION ALL
SELECT 'R02', SUM(R02) FROM m4_risk_classification
UNION ALL
SELECT 'R03', SUM(R03) FROM m4_risk_classification
UNION ALL
SELECT 'R04', SUM(R04) FROM m4_risk_classification
UNION ALL
SELECT 'R05', SUM(R05) FROM m4_risk_classification
UNION ALL
SELECT 'R06', SUM(R06) FROM m4_risk_classification
UNION ALL
SELECT 'R07', SUM(R07) FROM m4_risk_classification
UNION ALL
SELECT 'R08', SUM(R08) FROM m4_risk_classification;


-- Account-level risk analysis (keep results local)
SELECT
    account_id,
    COUNT(*) AS total_transactions,
    SUM(suspicious_flag) AS suspicious_transactions,
    ROUND(AVG(risk_score), 2) AS average_risk_score,
    MAX(risk_score) AS maximum_risk_score
FROM m4_risk_classification
GROUP BY account_id
ORDER BY maximum_risk_score DESC;


-- Payment mode risk analysis
SELECT
    transaction_mode,
    COUNT(*) AS total_transactions,
    SUM(suspicious_flag) AS suspicious_transactions,
    ROUND(AVG(risk_score), 2) AS average_risk_score
FROM m4_risk_classification
GROUP BY transaction_mode
ORDER BY average_risk_score DESC;
