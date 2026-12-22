
# Member 4 - Risk Analytics Engineer

## Contributor

- Name: Challa Charan Sai
- Project: Banking Transaction Intelligence
- Role: Risk Analytics Engineer
- Branch: day02/charan

## Project Overview

This module implements rule-based suspicious banking transaction
detection, risk scoring and risk classification using Python
and MySQL.

The objective is to identify potentially suspicious transaction
patterns and prioritize transactions for further investigation.

## Technology Stack

- Python 3.13.2
- Pandas
- MySQL 8.0.46
- MySQL Connector for Python
- Unit Testing (unittest)
- CSV
- Power BI integration
- Git and GitHub

## Dataset

The module uses the final cleaned banking dataset prepared
by Member 2.

| Dataset | Records |
|---|---:|
| Transactions | 1258 |
| Accounts | 418 |
| Customers | 320 |
| Branches | 12 |

Quarantined transactions and invalid accounts are excluded.

## Suspicious Activity Detection Rules

| Rule | Detection Condition | Points |
|---|---|---:|
| R01 | Amount above 15000 and up to 50000 | 30 |
| R02 | Amount above 50000 | 50 |
| R03 | At least 3 transactions within 10 minutes | 30 |
| R04 | Transaction between midnight and before 5 AM | 10 |
| R05 | At least 3 failures within 24 hours | 30 |
| R06 | Debit amount above 3 times historical average, with at least 3 previous successful debits | 25 |
| R07 | Different transaction locations within 30 minutes | 30 |
| R08 | Blocked or inactive account activity | 40 |

Risk points are added for triggered rules and capped at 100.
R01 and R02 are mutually exclusive.

## Risk Classification

| Risk Level | Score Range |
|---|---|
| Low | 0-29 |
| Medium | 30-59 |
| High | 60-79 |
| Critical | 80-100 |

## Final Results

| Metric | Value |
|---|---:|
| Total transactions | 1258 |
| Suspicious transactions | 296 |
| Transactions without indicators | 962 |
| Flagged percentage | 23.53% |
| Low risk | 1240 |
| Medium risk | 13 |
| High risk | 4 |
| Critical risk | 1 |
| High-priority transactions | 5 |
| Maximum risk score | 90 |
| Average risk score | 2.97 |

## Execution

From the repository root:

    python -m pip install -r risk_analytics/requirements.txt
    python risk_analytics/main.py

The pipeline generates seven CSV output files.

## MySQL Implementation

Database: Banking_Transaction_System

After completing Member 3's database setup and imports,
execute the following scripts in order:

1. 01_suspicious_activity.sql
2. 02_risk_scoring.sql
3. 03_risk_classification.sql
4. 04_risk_summary.sql

The scripts create five reusable MySQL views without
modifying the original banking tables.

## Python and MySQL Integration Validation

Run:

    python risk_analytics/validate_sql_results.py

Validation results:

- Transactions compared: 1258
- Risk-related columns compared: 12
- Individual values compared: 15096
- Unmatched transaction IDs: 0
- Mismatched values: 0
- Python and MySQL consistency: 100%

## Automated Unit Testing

Run:

    python -m unittest discover -s risk_analytics/tests -v

Results:

- Total tests: 10
- Passed: 10
- Failed: 0

## Output Files

- transaction_risk_scores.csv
- suspicious_transactions.csv
- high_priority_transactions.csv
- account_risk_summary.csv
- customer_risk_summary.csv
- rule_detection_summary.csv
- risk_level_summary.csv
- python_mysql_validation.csv

The primary transaction risk output is provided to Member 5
for Power BI dashboard development through an approved
team-sharing method.

Individual transaction, account and customer results are
kept local and excluded from Git tracking.

## Limitations

- The system uses proposed rule-based risk thresholds.
- Flagged transactions are not confirmed fraudulent transactions.
- Verified fraud labels are unavailable, so fraud detection
  accuracy cannot be measured.
- Restricted account detection uses the available account
  status snapshot rather than historical account status.
- R08 has no matches in the final dataset but is covered
  by synthetic Python unit tests.
- Geographic anomalies indicate differences in recorded
  locations, not proof of physical movement.

## Individual Contribution

Implemented suspicious activity detection, risk scoring,
risk classification, Python processing, SQL risk analytics,
integration validation, automated testing and Power BI-ready
output generation.
