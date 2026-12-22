# Dashboard Data Source & Reconciliation Mapping

Every visual, KPI card, and Excel worksheet reads directly from generated pipeline outputs without hardcoded sample values. Literal `"None"` or `"Normal / Unflagged"` labels in CSVs are preserved via `keep_default_na=False` so unflagged rows remain distinct from flagged rows (`NaN` parsing bugs prevented).

## 1. File-to-Visual Mapping

| Source CSV File | Rows | Used In Streamlit Section(s) | Used In Excel Sheet(s) |
| :--- | ---: | :--- | :--- |
| `dashboard/datasets/fact_transactions.csv` | 1,258 | Executive Overview, Transaction Analytics | Executive Dashboard, Transaction Analysis |
| `dashboard/datasets/transaction_investigation_table.csv` | 1,485 | Global Filters, Suspicious Monitoring, Risk Analysis | Executive KPIs, Raw Data |
| `dashboard/datasets/dim_customers.csv` | 320 | Customer & Branch Analytics | Customer Analysis |
| `dashboard/datasets/dim_accounts.csv` | 418 | Transaction Analytics (branch enrichment), Customer & Branch | Customer Analysis |
| `dashboard/datasets/dim_branches.csv` | 12 | Transaction Analytics, Customer & Branch | Branch Analysis |
| `dashboard/datasets/daily_transaction_trends.csv` | 82 | Baseline validation | Transaction Analysis |
| `dashboard/datasets/monthly_transaction_trends.csv` | 3 | Baseline validation | Executive Dashboard |
| `dashboard/datasets/top_10_active_accounts.csv` | 10 | Baseline validation | Transaction Analysis |
| `dashboard/datasets/transaction_mode_analysis.csv` | 5 | Baseline validation | Transaction Analysis |
| `dashboard/datasets/branch_wise_activity.csv` | 12 | Customer & Branch Analytics | Branch Analysis |
| `dashboard/datasets/kpi_summary.csv` | 9 | Cross-dataset validation engine | Validation Report |
| `reports/mission_04/suspicious_transactions.csv` | 255 | Cross-validation & alert audit | Suspicious Activities |
| `reports/mission_04/detection_rule_summary.csv` | 7 | Cross-validation & `R01`–`R07` parity | Suspicious Activities |
| `reports/mission_04/risk_classification_report.csv` | 3 | Cross-validation (`19 / 223 / 13`) | Risk Analysis |
| `reports/mission_04/account_risk_summary.csv` | 76 | Account escalation cross-check | Risk Analysis |
| `reports/mission_01/invalid_master_records.csv` | 2 | Data quality audit check | Data Quality |
| `reports/mission_02/quarantined_transactions.csv` | 3 | Customer & Branch QA expander | Data Quality |
| `reports/mission_02/inactive_blocked_transactions.csv` | 227 | Stream reconciliation (`227` check) | Data Quality |
| `reports/dataset_reconciliation_summary.csv` | 6 | Customer & Branch QA expander | Data Quality |

## 2. Double-Counting Prevention Rules Enforced in `dashboard/utils/data_loader.py`

1. **Stream Isolation:** `fact_transactions.csv` (`1,258` rows, `FINAL_ACCEPTED`) is strictly separated from `inactive_blocked_transactions.csv` (`227` rows, `ETL_INACTIVE_BLOCKED_REVIEW`). Total Debit/Credit/Failed KPIs count accepted transactions only.
2. **Multi-Rule Transaction Deduplication:** Flagged transactions (`255` unique IDs) can fire multiple rules (e.g., `R02; R03; R06` or `R01; R07`), resulting in `286` individual rule alerts. Distinct suspicious transaction cards count unique `transaction_id` values once (`255`), while the Seven-Rule chart explicitly displays rule trigger hits (`286`).
3. **Account Risk Hierarchy:** `76` distinct flagged accounts are rolled up by `highest_risk_category` (`6` High Risk + `63` Medium Risk + `7` Low Risk = `76`), distinguishing unique accounts from per-tier transaction slices (`6 + 66 + 8 = 80`).
