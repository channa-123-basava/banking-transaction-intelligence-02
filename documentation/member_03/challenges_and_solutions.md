# Member 03 Challenges & Solutions

1. **Challenge — Local Workstation MySQL Authentication Failure (`ERROR 1045`):**
   - *Problem:* Passwordless `root@127.0.0.1:3306` failed and Docker Desktop Engine was stopped.
   - *Solution:* Built graceful credential loading via `.env.example`, provided `docker-compose.yml` (`mysql:8.0.39`), refused to substitute SQLite, and emitted clear operator instructions instead of failing silently.
2. **Challenge — Idempotent Re-Runs Without `CREATE INDEX IF NOT EXISTS` Errors in MySQL 8.0:**
   - *Problem:* Standard MySQL 8.0 throws errors if `CREATE INDEX` runs twice without checking existence.
   - *Solution:* Implemented `_ensure_indexes_idempotent()` in `mysql_pipeline.py` querying `information_schema.STATISTICS`, paired with `INSERT ... ON DUPLICATE KEY UPDATE` so re-runs never duplicate records.
3. **Challenge — Preserving Legitimate NULL Emails/Phones Without Failing CSV Parse:**
   - *Problem:* Reading CSV strings turns blank fields into `""` rather than SQL `NULL`.
   - *Solution:* Added `_null_if_blank()` during tuple binding for `Customers` and nullable `Transactions` metadata columns.
