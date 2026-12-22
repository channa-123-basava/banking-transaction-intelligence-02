# Member 04 Screenshot Evidence Checklist

Pending manual screen captures (do not fabricate images):

1. `M04_detection_terminal_output.png` — Console output of `python src/member_04_suspicious_detection/detection_engine.py` displaying `R01`-`R07` counts and risk categories.
2. `M04_suspicious_transactions_csv.png` — Inspection of top `High Risk` alerts (`ACC00025`, `ACC00146`, `ACC00318`) showing exact rule triggers and reasons.
3. `M04_pytest_rules_passed.png` — Output of `pytest -v tests/test_04_detection_rules.py` (6/6 passed).
