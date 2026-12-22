# Member 04 Technical Implementation

## 1. Seven Detection Rules (`src/member_04_suspicious_detection/detection_engine.py`)

- **R01 (`r01_high_value_amount = 50000.0`, weight `25`):** Flags single transactions `>= INR 50,000` (`8` alerts in canonical run; max `TXN000001` at `INR 275,000` on `ACC00318`).
- **R02 (`r02_rapid_window_minutes = 10`, weight `25`):** Groups transactions per `account_id` sorted by `transaction_datetime`, flagging consecutive pairs within `<= 10` minutes (`16` alerts: `4` accepted on `ACC00031`, `12` review on `ACC00025`).
- **R03 (`r03_max_daily_transactions = 10`, weight `30`):** Flags all transactions for an `(account_id, transaction_date)` pair exceeding `10` daily attempts (`12` alerts on `ACC00025`, `2026-12-15`).
- **R04 (`150 km`, `120 min`, `500 km/h`, weight `35`):** Calculates Haversine great-circle speed across consecutive cities mapped in `location_coordinates.csv` (`5` alerts across `4` accounts). If coordinates are missing, marks pair `Not Evaluable` rather than inventing distances.
- **R05 (`r05_min_consecutive_failures = 2`, weight `25`):** Tracks per-account chronological sequences where `>= 2` consecutive `failed` transactions are followed immediately by a `success` transaction (`7` alerts across `7` accounts).
- **R06 (`inactive`, `blocked`, weight `40`):** Flags every transaction attempted against an Inactive or Blocked account (`227` alerts across `56` accounts in the `ETL_INACTIVE_BLOCKED_REVIEW` stream).
- **R07 (`3.0x` peer debit mean, `>= 3` historical debits, `>= 10,000 INR`, weight `30`):** Computes historical peer debit average per account excluding the candidate transaction and flags extreme debit spikes (`11` alerts across `11` accounts).

## 2. Explainable Scoring & Output Generation

For each flagged transaction, weights of triggered rules sum (capped at `100`):
- `0–29` -> **Low Risk** (`13` alerts)
- `30–54` -> **Medium Risk** (`223` alerts)
- `>= 55` -> **High Risk** (`19` alerts across `6` accounts, led by `ACC00025` score `100` from `R02+R03+R06`)

All 5 Member 04 CSV reports feed directly into Member 05's Power BI dashboard prep (`dashboard_prep.py`).
