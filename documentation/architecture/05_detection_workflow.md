# Suspicious Activity Detection & Risk Scoring Workflow

## 1. Seven-Rule Engine Pipeline (`src/member_04_suspicious_detection/detection_engine.py`)

```mermaid
flowchart TD
    IN1["cleaned_transactions.csv (1,258 FINAL_ACCEPTED)"] --> ENGINE["Detection Engine (config/detection_rules.yaml)"]
    IN2["inactive_blocked_transactions.csv (227 ETL_INACTIVE_BLOCKED_REVIEW)"] --> ENGINE
    ACCTS["clean_accounts.csv + clean_accounts/raw status"] --> ENGINE
    COORDS["config/location_coordinates.csv (8 Verified City Coordinates)"] --> ENGINE

    ENGINE --> R01["R01: High-Value (>= INR 50,000) [Weight: 25]"]
    ENGINE --> R02["R02: Rapid Sequence (<= 10 min, >= 2 tx) [Weight: 25]"]
    ENGINE --> R03["R03: High Daily Frequency (> 10 tx/day) [Weight: 30]"]
    ENGINE --> R04["R04: Geographical Anomaly (> 150 km in <= 120 min, > 500 km/h) [Weight: 35]"]
    ENGINE --> R05["R05: >= 2 Failed Then Success [Weight: 25]"]
    ENGINE --> R06["R06: Inactive / Blocked Account Attempt [Weight: 40]"]
    ENGINE --> R07["R07: Debit Spike (>= 3.0x Mean & >= INR 10,000) [Weight: 30]"]

    R01 & R02 & R03 & R04 & R05 & R06 & R07 --> AGG["Aggregate Triggered Rules per Transaction (Capped Risk Score 0-100)"]
    AGG -->|"Score <= 29"| LOW["Low Risk (13 alerts)"]
    AGG -->|"Score 30..54"| MED["Medium Risk (223 alerts)"]
    AGG -->|"Score >= 55"| HIGH["High Risk (19 alerts / 6 accounts)"]
    LOW & MED & HIGH --> OUT["suspicious_transactions.csv, account_risk_summary.csv, detection_rule_summary.csv"]
```

## 2. Explainable Risk Classification & Safe Investigation Language

| Score Band | Category | Hackathon Output Count | Unique Accounts | Flagged Amount (INR) | Operational Meaning |
| :--- | :--- | ---: | ---: | ---: | :--- |
| `0 - 29` | **Low Risk** | 13 | 8 | 577,243.62 | Single minor/moderate rule trigger; routine analyst queue |
| `30 - 54` | **Medium Risk** | 223 | 66 | 500,460.48 | Elevated single rule (`R03`, `R04`, `R06`, `R07`) requiring account verification |
| `55 - 100` | **High Risk** | 19 | 6 | 387,545.15 | Compound multi-rule anomaly (e.g., `ACC00025` triggering `R02+R03+R06` = `100`) |

> **Compliance Rule:** Every output report includes the notice *"Alert indicates investigation priority, NOT proof of fraud."* If location coordinates are missing in `location_coordinates.csv`, `R04` marks the pair `Not Evaluable` instead of fabricating distances.
