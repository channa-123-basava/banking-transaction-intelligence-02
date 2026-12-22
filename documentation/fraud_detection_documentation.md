# Suspicious Activity Detection Documentation

## 1. Configurable Rule Engine (`src/member_04_suspicious_detection/detection_engine.py`)

Evaluates both `FINAL_ACCEPTED` (`1,258`) and `ETL_INACTIVE_BLOCKED_REVIEW` (`227`) using [config/detection_rules.yaml](../config/detection_rules.yaml) and [config/location_coordinates.csv](../config/location_coordinates.csv):

| Rule ID | Condition | Weight | Accepted Alerts | Inactive/Blocked Alerts | Total Alerts |
| :--- | :--- | ---: | ---: | ---: | ---: |
| **R01** | Amount `>= INR 50,000` | 25 | 8 | 0 | 8 |
| **R02** | Rapid consecutive tx `<= 10 min` | 25 | 4 | 12 | 16 |
| **R03** | Daily tx count `> 10` on same day | 30 | 0 | 12 | 12 |
| **R04** | Distance `> 150 km`, `<= 120 min`, speed `> 500 km/h` | 35 | 4 | 1 | 5 |
| **R05** | `>= 2` failed tx followed by success | 25 | 7 | 0 | 7 |
| **R06** | Transaction attempted on `Inactive`/`Blocked` account | 40 | 0 | 227 | 227 |
| **R07** | Debit `>= 3.0x` peer mean & `>= INR 10,000` | 30 | 10 | 1 | 11 |

## 2. Risk Classification & Investigation Policy

- **Total Flagged Transactions:** `255` across `76` unique accounts (`19` High Risk across `6` accounts, `223` Medium Risk across `66` accounts, `13` Low Risk across `8` accounts).
- **Important Investigative Note:** Flagged outputs identify anomalous transactions requiring analyst verification — **never proof of fraud**. Unmapped geographic locations increment `r04_not_evaluable_count` rather than fabricating coordinates.
