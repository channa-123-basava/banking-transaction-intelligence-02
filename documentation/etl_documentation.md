# ETL & Reconciliation Documentation

## 1. Stage-by-Stage Transformation Pipeline

- **Master Data Management:** `12` Branches -> `12` Clean; `320` Customers -> `320` Clean (`2` nullable contact fields retained); `420` Accounts -> `418` Clean (`ACC00016` overdraft kept) + `2` Invalid (`ACC00011` missing `CUST9999`, `ACC00021` branch mismatch).
- **Transaction Processing and ETL:** `1,503` Raw -> `-2` exact duplicates -> `1,501` -> `-6` incomplete & `-234` Stage 2 review/invalid (`227` Inactive/Blocked held for Rule `R06` + `7` amount/attribute failures including `TXN000101..103`) -> `1,261` clean -> `-3` Quarantined (`2x TXN000009` conflicting amounts, `1x TXN001418 -> ACC00011`) -> **`1,258` Final MySQL-Ready Transactions**.

## 2. Negative Amount Investigation & Checkpoint Recovery

- Non-positive amounts trigger `_classify_negative_amount()` rather than blind deletion, distinguishing possible negative credit reversals from invalid debits/zeros.
- Every run records SHA-256 input checksums and exact row reconciliation in `reports/mission_02/etl_run_checkpoint.json` and [reports/dataset_reconciliation_report.md](../reports/dataset_reconciliation_report.md).
