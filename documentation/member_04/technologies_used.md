# Technologies Used by Member 04

| Technology | Actual Usage |
| :--- | :--- |
| **Python 3.14** | Rule evaluation engine (`detection_engine.py`), Haversine distance calculation (`math`), dataclasses |
| **Pandas 3.0.2** | Time-series sorting, account grouping, debit peer mean statistics, multi-stream CSV aggregation |
| **PyYAML** | Reads configurable rule thresholds, weights, and risk score cutoffs from `config/detection_rules.yaml` |
| **pytest 9.2.0** | Independent verification of rules `R01`–`R07` + `Not Evaluable` location tests (`tests/test_04_detection_rules.py`) |
