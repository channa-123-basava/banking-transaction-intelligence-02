# Member 04 Testing & Validation

- **Automated Tests Run:** `pytest -v tests/test_04_detection_rules.py` -> **6 passed, 0 failed** (`Python 3.14.2`).
  - Verified `R01`, `R02`, `R03`, `R04` (both true impossible-travel trigger and explicit `Not Evaluable` increment when city coordinates are absent), `R05`, `R06`, `R07`, and canonical multi-stream output (`100%` of rules firing > 0 times with investigation disclaimer intact).
- **Canonical Detection Audit Results (`1,485` total rows evaluated):**
  - `R01`: `8` alerts | `R02`: `16` alerts | `R03`: `12` alerts | `R04`: `5` alerts | `R05`: `7` alerts | `R06`: `227` alerts | `R07`: `11` alerts.
  - Note overlap: some high-risk transactions fire multiple rules simultaneously (e.g., `TXN000021`..`TXN000032` trigger `R02; R03; R06`), yielding `255` unique flagged transactions across `76` accounts.
