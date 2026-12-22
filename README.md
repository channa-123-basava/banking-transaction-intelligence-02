# Banking Transaction Intelligence

HCLTech Hackathon — Day 02 (22 December 2026)

A banking transaction monitoring system that processes master and transaction data, reconciles MySQL results, identifies risk indicators and provides an interactive Power BI report. Risk alerts support investigation; they are not confirmation of fraud.

## Team

- Channabasava — Team Lead; MySQL database and SQL investigation handover
- Mohammad Siddiq Shaik
- Premchand — ETL and final cleaned handover
- Challa Charan Sai — risk analytics and classification
- Nimmanapalli Ukesh Reddy — Power BI dashboard and final integration

Master-data and transaction-cleaning tasks are shared upstream workstreams. See the respective member contributions for detailed ownership.

## Architecture

![System architecture](documentation/architecture_diagram.png)

Four banking CSVs → Python/Pandas ETL and quality checks → approved handover → MySQL tables → SQL investigation and risk views → Power BI report. Invalid, incomplete and quarantined records are separated.

## Repository components

| Location | Purpose |
| --- | --- |
| `Data/`, `Python/`, `reports/` | Data quality and ETL (Member 2) |
| `output/final_handover/` | Approved input files and quality summaries |
| `Member_3_Database_Engineering/` | MySQL schema, investigation scripts and results |
| `risk_analytics/` | Member 4 detection engine, scoring, SQL views and tests |
| `dashboard/` | Power BI project / PBIX and integration scripts (Member 5) |
| `documentation/` | Architecture, validation reports and contribution documentation |
| `demo/` | Demonstration script |

The final team leader should review the contribution pull request and verify the integrated deliverables.

## Setup and execution (Windows)

1. Clone the repository and obtain the approved final handover from the team's merged branch. Do not substitute raw data for the handover.
2. Install Python, pandas, mysql-connector-python, MySQL Server, Power BI Desktop and the compatible MySQL Connector/NET.
3. Follow Member 2’s documentation for ETL. Use the four approved CSVs in `output/final_handover/`. Do not copy them into a second data folder.
4. Start MySQL. From the repository root run:

   ```cmd
   python dashboard\setup_mysql.py
   python dashboard\setup_risk.py
   ```

   Enter the local MySQL root password at the concealed prompts. The first script validates the handover against Member 3’s SQL references and initializes empty tables, or checks existing rows without overwriting them. The second creates/replaces Member 4’s five risk views after comparing the existing source rows, and compares 12 risk-related fields for each transaction. Stop and investigate any mismatch. The scripts use repository-relative paths. Add `--offline` to either command to check the handover without connecting to MySQL.

5. Open `dashboard/banking_dashboard.pbip` in Power BI Desktop. Click Home > Refresh, authenticate to your local MySQL server and approve the intended read-only native queries. Inspect all three pages and clear filters. Save the final PBIX after verification.
6. For independent SQL investigations, see Member 3’s `SQL_Scripts/09_SQL_Investigations.sql`. Do not rerun initial loads or indexes on a populated database.
7. Do not commit credentials, private individual-level risk results, local Power BI caches or duplicate source data.

## Reconciled results

| Metric | Result |
| --- | ---: |
| Customers / accounts / branches | 320 / 418 / 12 |
| Accepted transaction attempts | 1,258 |
| Successful / failed / pending | 1,116 / 108 / 34 |
| Successful debit (INR) | 1,951,875.64 |
| Successful credit (INR) | 807,734.66 |
| Success rate | 88.71% |
| Flagged / unflagged | 296 / 962 |
| Flagged share | 23.53% |
| Low / Medium / High / Critical | 1,240 / 13 / 4 / 1 |
| High-priority | 5 |
| Mean / maximum risk score | 2.97 / 90 |

All four SQL aggregate references (mode, branch, daily, monthly) matched the approved data. The local MySQL risk comparison passed: 1,258 transactions × 12 fields = 15,096 values, zero mismatches. Ten independent risk unit tests passed.

## Dashboard

- Transaction Overview: attempts, successful debit and credit, failures, success rate, trends, modes and branches.
- Account Analysis: top-ten ranking, account activity, types/statuses and outcomes.
- Risk Monitoring: suspicious count, risk distribution, rule counts and score metrics.
- Slicers: date, branch, transaction mode and risk category.

The MySQL-connected overview and UPI filter (478) were verified before the last risk integration. Final refreshed page rendering, risk filtering and saved PBIX still require local verification.

## Risk logic and limitations

The published Member 4 implementation has eight rules and four categories. This differs from the assignment's seven rules and three categories: high-value bands are split, late-night activity is added, there is no separate >10 transactions/day rule, and repeated failures do not require a following success. The team lead must review alignment before claiming full completion. No rules were silently changed by the BI integration. Risk alerts are not fraud labels; accuracy cannot be inferred.

## Evidence and demonstration

- `documentation/member5_mysql_validation.json` — verified local MySQL load and source reconciliation
- `documentation/member5_risk_validation.json` — verified local risk comparison
- `documentation/member5_testing_summary.csv` — test status and pending checks
- `documentation/final_documentation.docx` — integration-stage project documentation
- `demo/demo_script.txt` — presentation sequence

## Submission status

Integration validation passed. Final report screenshots, Power BI refresh and risk filtering, PBIX export, complete demo, reviewed PR and merge are pending. Member 5 works on `day02/ukesh`; target branch to be confirmed by the team lead.
