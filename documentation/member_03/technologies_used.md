# Technologies Used by Member 03

| Technology | Actual Usage |
| :--- | :--- |
| **MySQL 8.0** | Relational storage engine (`Banking_Transaction_System` database, InnoDB FKs, `CHECK` constraints) |
| **SQL** | 4 DDL/index scripts + 15 analytical investigation queries (`JOIN`, `GROUP BY`, `CTEs`, `LAG()`/`SUM()` window functions) |
| **Python 3.14 & PyMySQL 1.2.4** | Transactional DB client (`mysql_pipeline.py`) with parametrized batch UPSERTs |
| **python-dotenv** | Secure `.env` credential loading without committing passwords to Git |
| **Docker Compose** | Optional reproducible container definition (`docker-compose.yml` pinning `mysql:8.0.39`) |
| **pytest 9.2.0 & unittest.mock** | Schema verification + mocked idempotency unit tests (`tests/test_03_database_sql.py`) |
