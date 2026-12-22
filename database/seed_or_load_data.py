"""CLI entrypoint for seeding/loading MySQL database `Banking_Transaction_System`."""

from __future__ import annotations

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.member_03_database_sql.mysql_pipeline import run_mission_03


def main() -> int:
    result = run_mission_03()
    print(result.message)
    if result.connected:
        print("Table counts:", result.table_counts)
        print("Verification passed:", result.verification_passed)
        print("SQL query CSVs generated:", len(result.query_outputs))
        return 0 if result.verification_passed else 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
