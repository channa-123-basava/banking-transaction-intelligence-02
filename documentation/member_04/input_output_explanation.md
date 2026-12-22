# Member 04 Input & Output Explanation

## 1. Inputs

- `reports/mission_02/cleaned_transactions.csv` (`1,258` accepted active transactions)
- `reports/mission_02/inactive_blocked_transactions.csv` (`227` inactive/blocked transactions held for `R06` & `R03`)
- `reports/mission_01/clean_accounts.csv` (maps `account_id -> customer_id`)
- `config/detection_rules.yaml` & `config/location_coordinates.csv`

## 2. Outputs Generated (`reports/mission_04/`)

| Output File | Records | Explanation & Member 05 Usage |
| :--- | ---: | :--- |
| `suspicious_transactions.csv` | 255 | Every flagged transaction with `transaction_id`, `account_id`, `customer_id`, `detection_rule_id`, `risk_category`, `risk_score`, `reason_for_flagging`, `detection_timestamp`, `investigation_status`, `source_stream` |
| `risk_classification_report.csv` | 3 | `High Risk` (`19`), `Medium Risk` (`223`), `Low Risk` (`13`) counts, amounts & action disclaimer |
| `account_risk_summary.csv` | 76 | Account-level risk rollup identifying the `6` High-Risk accounts led by `ACC00025`, `ACC00146`, `ACC00057`, `ACC00318`, `ACC00031`, `ACC00255` |
| `detection_rule_summary.csv` | 7 | Counts split by `FINAL_ACCEPTED` vs `ETL_INACTIVE_BLOCKED_REVIEW` for all 7 rules (`R01`–`R07`) |
| `fraud_detection_summary.csv` | 11 | Headline KPI summary consumed in end-to-end validation |
