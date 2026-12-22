# Member 01 Testing & Validation

## 1. Tests Executed

- **Suite Run:** `pytest -v tests/test_01_master_data.py member1_master_data/tests/test_master_data.py`
- **Outcome:** **30 passed, 0 failed** (`27` in `member1_master_data/tests/test_master_data.py` + `3` in `tests/test_01_master_data.py`), executed under Python `3.14.2` / pytest `9.2.0`.

## 2. Key Scenarios Verified

| Test Scope | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- |
| Missing / empty CSV files | Safe exception handling without crash | Handled cleanly | Passed |
| Email & phone validation rules | Invalid formats rejected; blank allowed in SQL NULL mode | Verified across 10 parametrized invalid cases | Passed |
| Negative account balance retention | Overdraft accounts retained with review flag | `ACC00016` (`-3,493.85`) and `SYN_A002` (`-1,250.50`) kept | Passed |
| Missing Customer FK & Branch mismatch | Rejected to `invalid_master_records.csv` with explicit code | `ACC00011`, `ACC00021`, `SYN_A999`, `SYN_A998` rejected | Passed |
| Handover parity check | `only_in_regenerated == 0`, `only_in_handover == 0` | `320 / 418 / 12` exact match verified | Passed |
