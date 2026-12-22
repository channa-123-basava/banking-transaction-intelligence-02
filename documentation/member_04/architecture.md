# Member 04 Individual Architecture

```mermaid
flowchart TD
    S1["Member 2: cleaned_transactions.csv (1,258 FINAL_ACCEPTED)"] --> DET["detect_suspicious_transactions()"]
    S2["Member 2: inactive_blocked_transactions.csv (227 REVIEW)"] --> DET
    CFG["config/detection_rules.yaml + config/location_coordinates.csv"] --> DET
    ACC["Member 1: clean_accounts.csv (customer_id lookup)"] --> DET

    DET --> R_ALL["Evaluate Rules R01 through R07 Independently"]
    R_ALL --> SCORE["Additive Risk Scoring (Capped 0-100: Low / Medium / High Risk)"]
    SCORE --> REP["Export 5 Investigation CSVs (reports/mission_04/)"]
    REP --> M5["Member 5 Power BI Dashboard Marts (transaction_investigation_table)"]
```
