# Member 04 Individual Contribution Report

## 1. Member Overview

- **Member:** Member 4 — **Suspicious Activity Detection Engine**
- **Assigned Responsibility:** Implementing all seven configurable fraud/anomaly detection rules (`R01`–`R07`), explainable additive risk scoring (`Low`, `Medium`, `High`), geographical distance verification via verified coordinates, and analyst investigation reporting.
- **Why This Component Is Needed:** Clean transactions loaded into MySQL still hide behavioral risk patterns (velocity bursts, impossible geographical travel, high-value anomalies, failed-then-success brute-force patterns, debit spikes, and attempts on inactive/blocked accounts). Detection converts raw ledger events into prioritized investigation leads.

## 2. Summary of Deliverables Built

1. **Externalized Threshold & Weight Configuration (`config/detection_rules.yaml` & `config/location_coordinates.csv`):**
   - Stores rule thresholds (`R01` `50,000 INR`, `R02` `10 min`, `R03` `>10 tx/day`, `R04` `150 km / 120 min / 500 km/h`, `R05` `>=2 failures`, `R07` `3.0x mean & >=10,000 INR`) and rule weights (`25`–`40`).
   - Explicit 8-city coordinate catalog so `R04` computes true Haversine distances instead of hardcoding or guessing coordinates.
2. **Detection Engine (`src/member_04_suspicious_detection/detection_engine.py`):**
   - Evaluates both `FINAL_ACCEPTED` (`1,258` rows) and `ETL_INACTIVE_BLOCKED_REVIEW` (`227` rows) streams with `source_stream` attribution.
   - Outputs `255` flagged alerts across `76` unique accounts (`19` High Risk across `6` accounts, `223` Medium Risk, `13` Low Risk), explicitly marked as investigation leads rather than proof of fraud.
3. **Standalone Unit Test Coverage (`tests/test_04_detection_rules.py`):**
   - All `7` rules (`R01`–`R07`) plus `R04` missing-coordinate `Not Evaluable` behavior tested independently (`6/6` passed).
