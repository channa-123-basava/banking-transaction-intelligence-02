"""Automated pytest suite for Member 1 Master Data Inspection & Cleaning.

All test cases use temporary synthetic fixtures via pytest's `tmp_path` and never
write to or read from `data/raw/` or `data/cleaned/`.
"""

from __future__ import annotations

import csv
from datetime import date
from pathlib import Path
import sys

import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from member1_master_data.clean_master_data import (
    main as clean_main,
    run_master_data_pipeline,
)
from member1_master_data.inspect_master_data import main as inspect_main


CUSTOMER_HEADERS = [
    "customer_id",
    "customer_name",
    "email",
    "phone_number",
    "city",
    "state",
    "registration_date",
]
ACCOUNT_HEADERS = [
    "account_id",
    "customer_id",
    "account_type",
    "branch_name",
    "account_open_date",
    "account_status",
    "available_balance",
]
BRANCH_HEADERS = [
    "branch_id",
    "branch_name",
    "city",
    "state",
    "branch_manager",
]


def _write_csv(path: Path, headers: list[str], rows: list[list[str]]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(headers)
        writer.writerows(rows)
    return path


def _make_dirs(tmp_path: Path) -> dict[str, Path]:
    dirs = {
        "raw": tmp_path / "raw",
        "cleaned": tmp_path / "cleaned",
        "invalid": tmp_path / "invalid",
        "reports": tmp_path / "reports",
    }
    for d in dirs.values():
        d.mkdir(parents=True, exist_ok=True)
    return dirs


def _write_baseline_valid_files(raw_dir: Path) -> None:
    _write_csv(
        raw_dir / "customer_master.csv",
        CUSTOMER_HEADERS,
        [
            [
                "C001",
                "  ananya   sharma ",
                "ANANYA.SHARMA@EXAMPLE.COM",
                "+91 9876543210",
                "  bengaluru ",
                "ka",
                "15-01-2024",
            ],
            [
                "C002",
                "rohan verma",
                "rohan.verma@example.org",
                "9123456789",
                "mumbai",
                "mh",
                "2024/02/20",
            ],
        ],
    )
    _write_csv(
        raw_dir / "branch_master.csv",
        BRANCH_HEADERS,
        [
            ["B001", "  koramangala   main ", "bengaluru", "KA", "suresh rao"],
            ["B002", "fort mumbai", "mumbai", "MH", "meera nair"],
        ],
    )
    _write_csv(
        raw_dir / "account_master.csv",
        ACCOUNT_HEADERS,
        [
            [
                "A001",
                "C001",
                "  savings ",
                "Koramangala Main",
                "2024-03-01",
                "active",
                "15000.50",
            ],
            [
                "A002",
                "C002",
                "CURRENT",
                "  fort   mumbai ",
                "05-04-2024",
                "Inactive",
                "0",
            ],
        ],
    )


def test_01_missing_input_files(tmp_path: Path) -> None:
    dirs = _make_dirs(tmp_path)
    result = run_master_data_pipeline(
        raw_dir=dirs["raw"],
        cleaned_dir=dirs["cleaned"],
        invalid_dir=dirs["invalid"],
        reports_dir=dirs["reports"],
        max_date=date(2026, 12, 22),
    )

    for res in result.inspection_results:
        assert res.status == "MISSING_FILE"

    for key, outcome in result.cleaning_outcomes.items():
        assert outcome.file_status == "MISSING_FILE"
        assert outcome.raw_rows == 0
        assert outcome.clean_rows == 0
        assert outcome.invalid_rows == 0
        assert outcome.reconciliation_passed

    assert (dirs["reports"] / "master_data_schema_report.csv").is_file()
    assert (dirs["reports"] / "master_data_processing_summary.csv").is_file()
    assert (dirs["cleaned"] / "clean_customers.csv").is_file()


def test_02_empty_csv_files(tmp_path: Path) -> None:
    dirs = _make_dirs(tmp_path)
    (dirs["raw"] / "customer_master.csv").write_text("", encoding="utf-8")
    (dirs["raw"] / "account_master.csv").write_text("\n   \n", encoding="utf-8")
    _write_csv(dirs["raw"] / "branch_master.csv", BRANCH_HEADERS, [])

    result = run_master_data_pipeline(
        raw_dir=dirs["raw"],
        cleaned_dir=dirs["cleaned"],
        invalid_dir=dirs["invalid"],
        reports_dir=dirs["reports"],
        max_date=date(2026, 12, 22),
    )

    statuses = {r.spec.dataset_key: r.status for r in result.inspection_results}
    assert statuses["customer_master"] == "EMPTY_FILE"
    assert statuses["account_master"] == "EMPTY_FILE"
    assert statuses["branch_master"] == "NO_DATA_ROWS"

    for outcome in result.cleaning_outcomes.values():
        assert outcome.clean_rows == 0
        assert outcome.invalid_rows == 0
        assert outcome.reconciliation_passed


def test_03_exact_duplicate_records(tmp_path: Path) -> None:
    dirs = _make_dirs(tmp_path)
    _write_baseline_valid_files(dirs["raw"])
    _write_csv(
        dirs["raw"] / "customer_master.csv",
        CUSTOMER_HEADERS,
        [
            ["C001", "Ananya Sharma", "ananya@example.com", "9876543210", "Bengaluru", "KA", "2024-01-15"],
            ["C001", " ananya sharma ", "ANANYA@EXAMPLE.COM", "9876543210", "bengaluru", "Karnataka", "2024-01-15"],
            ["C002", "Rohan Verma", "rohan@example.org", "9123456789", "Mumbai", "MH", "2024-02-20"],
        ],
    )

    result = run_master_data_pipeline(
        raw_dir=dirs["raw"],
        cleaned_dir=dirs["cleaned"],
        invalid_dir=dirs["invalid"],
        reports_dir=dirs["reports"],
        max_date=date(2026, 12, 22),
    )

    cust_out = result.cleaning_outcomes["customer_master"]
    assert cust_out.raw_rows == 3
    assert cust_out.clean_rows == 2
    assert cust_out.invalid_rows == 1
    assert cust_out.exact_duplicate_rejected == 1
    assert "EXACT_DUPLICATE_ROW" in cust_out.invalid_df["rejection_reasons"].iloc[0]
    assert int(cust_out.invalid_df["source_row_number"].iloc[0]) == 2


def test_04_conflicting_duplicate_primary_keys(tmp_path: Path) -> None:
    dirs = _make_dirs(tmp_path)
    _write_baseline_valid_files(dirs["raw"])
    # Conflicting C001 across two rows -> BOTH must be rejected, never arbitrarily selected.
    _write_csv(
        dirs["raw"] / "customer_master.csv",
        CUSTOMER_HEADERS,
        [
            ["C001", "Ananya Sharma", "ananya@example.com", "9876543210", "Bengaluru", "KA", "2024-01-15"],
            ["C001", "Ananya Rao", "ananya.rao@example.com", "9876543211", "Pune", "MH", "2024-01-15"],
            ["C002", "Rohan Verma", "rohan@example.org", "9123456789", "Mumbai", "MH", "2024-02-20"],
        ],
    )
    # Conflicting A002 across two rows -> BOTH rejected.
    _write_csv(
        dirs["raw"] / "account_master.csv",
        ACCOUNT_HEADERS,
        [
            ["A001", "C001", "Savings", "Koramangala Main", "2024-03-01", "Active", "1000.00"],
            ["A002", "C002", "Savings", "Fort Mumbai", "2024-04-05", "Active", "500.00"],
            ["A002", "C002", "Current", "Fort Mumbai", "2024-04-05", "Active", "750.00"],
        ],
    )
    # Conflicting B001 across two rows -> BOTH rejected.
    _write_csv(
        dirs["raw"] / "branch_master.csv",
        BRANCH_HEADERS,
        [
            ["B001", "Koramangala Main", "Bengaluru", "KA", "Suresh Rao"],
            ["B001", "Koramangala Main", "Mysuru", "KA", "Suresh Rao"],
            ["B002", "Fort Mumbai", "Mumbai", "MH", "Meera Nair"],
        ],
    )

    result = run_master_data_pipeline(
        raw_dir=dirs["raw"],
        cleaned_dir=dirs["cleaned"],
        invalid_dir=dirs["invalid"],
        reports_dir=dirs["reports"],
        max_date=date(2026, 12, 22),
    )

    cust_out = result.cleaning_outcomes["customer_master"]
    assert cust_out.clean_df["customer_id"].tolist() == ["C002"]
    assert cust_out.conflicting_pk_rejected == 2
    assert all(
        "CONFLICTING_DUPLICATE_CUSTOMER_ID" in reason
        for reason in cust_out.invalid_df["rejection_reasons"].tolist()
    )

    acc_out = result.cleaning_outcomes["account_master"]
    assert acc_out.clean_rows == 0
    assert acc_out.invalid_rows == 3
    # A001 fails because C001 and Koramangala Main had conflicting master definitions.
    a001_reason = acc_out.invalid_df.loc[
        acc_out.invalid_df["account_id"] == "A001", "rejection_reasons"
    ].iloc[0]
    assert "CONFLICTING_CUSTOMER_REFERENCE" in a001_reason
    assert "AMBIGUOUS_BRANCH_REFERENCE" in a001_reason

    ri_df = pd.read_csv(dirs["reports"] / "referential_integrity_report.csv")
    assert "CONFLICTING_DUPLICATE_CUSTOMER_ID" in ri_df["issue_type"].values
    assert "CONFLICTING_DUPLICATE_ACCOUNT_ID" in ri_df["issue_type"].values
    assert "CONFLICTING_DUPLICATE_BRANCH_ID" in ri_df["issue_type"].values


def test_05_missing_customer_ids(tmp_path: Path) -> None:
    dirs = _make_dirs(tmp_path)
    _write_baseline_valid_files(dirs["raw"])
    _write_csv(
        dirs["raw"] / "customer_master.csv",
        CUSTOMER_HEADERS,
        [
            ["", "Missing Id User", "missing@example.com", "9876543210", "Pune", "MH", "2024-01-15"],
            ["C002", "Rohan Verma", "rohan@example.org", "9123456789", "Mumbai", "MH", "2024-02-20"],
        ],
    )
    _write_csv(
        dirs["raw"] / "account_master.csv",
        ACCOUNT_HEADERS,
        [
            ["A001", "", "Savings", "Koramangala Main", "2024-03-01", "Active", "1000.00"],
            ["A002", "C002", "Current", "Fort Mumbai", "2024-04-05", "Active", "200.00"],
        ],
    )

    result = run_master_data_pipeline(
        raw_dir=dirs["raw"],
        cleaned_dir=dirs["cleaned"],
        invalid_dir=dirs["invalid"],
        reports_dir=dirs["reports"],
        max_date=date(2026, 12, 22),
    )

    cust_invalid = result.cleaning_outcomes["customer_master"].invalid_df
    assert "MISSING_REQUIRED_FIELD:customer_id" in cust_invalid["rejection_reasons"].iloc[0]

    acc_invalid = result.cleaning_outcomes["account_master"].invalid_df
    assert "MISSING_CUSTOMER_ID" in acc_invalid["rejection_reasons"].iloc[0]


@pytest.mark.parametrize(
    "bad_email",
    ["plainaddress", "user@", "@domain.com", "user..name@example.com", "user@domain.c"],
)
def test_06_invalid_emails(tmp_path: Path, bad_email: str) -> None:
    dirs = _make_dirs(tmp_path)
    _write_baseline_valid_files(dirs["raw"])
    _write_csv(
        dirs["raw"] / "customer_master.csv",
        CUSTOMER_HEADERS,
        [
            ["C001", "Test User", bad_email, "9876543210", "Pune", "MH", "2024-01-15"],
        ],
    )

    result = run_master_data_pipeline(
        raw_dir=dirs["raw"],
        cleaned_dir=dirs["cleaned"],
        invalid_dir=dirs["invalid"],
        reports_dir=dirs["reports"],
        max_date=date(2026, 12, 22),
    )

    cust_out = result.cleaning_outcomes["customer_master"]
    assert cust_out.clean_rows == 0
    assert cust_out.invalid_rows == 1
    assert "INVALID_EMAIL_FORMAT" in cust_out.invalid_df["rejection_reasons"].iloc[0]


@pytest.mark.parametrize(
    "bad_phone",
    ["12345", "98765abcde", "0000000000", "+1234567890123456", "98+76543210"],
)
def test_07_invalid_phone_numbers(tmp_path: Path, bad_phone: str) -> None:
    dirs = _make_dirs(tmp_path)
    _write_baseline_valid_files(dirs["raw"])
    _write_csv(
        dirs["raw"] / "customer_master.csv",
        CUSTOMER_HEADERS,
        [
            ["C001", "Test User", "valid@example.com", bad_phone, "Pune", "MH", "2024-01-15"],
        ],
    )

    result = run_master_data_pipeline(
        raw_dir=dirs["raw"],
        cleaned_dir=dirs["cleaned"],
        invalid_dir=dirs["invalid"],
        reports_dir=dirs["reports"],
        max_date=date(2026, 12, 22),
    )

    cust_out = result.cleaning_outcomes["customer_master"]
    assert cust_out.clean_rows == 0
    assert "INVALID_PHONE_NUMBER" in cust_out.invalid_df["rejection_reasons"].iloc[0]


def test_08_invalid_dates(tmp_path: Path) -> None:
    dirs = _make_dirs(tmp_path)
    _write_baseline_valid_files(dirs["raw"])
    _write_csv(
        dirs["raw"] / "customer_master.csv",
        CUSTOMER_HEADERS,
        [
            ["C001", "Bad Date", "c1@example.com", "9876543210", "Pune", "MH", "2024-02-30"],
            ["C002", "Future Date", "c2@example.com", "9876543211", "Pune", "MH", "2099-01-01"],
        ],
    )
    _write_csv(
        dirs["raw"] / "account_master.csv",
        ACCOUNT_HEADERS,
        [
            ["A001", "C001", "Savings", "Koramangala Main", "not-a-date", "Active", "100.00"],
        ],
    )

    result = run_master_data_pipeline(
        raw_dir=dirs["raw"],
        cleaned_dir=dirs["cleaned"],
        invalid_dir=dirs["invalid"],
        reports_dir=dirs["reports"],
        max_date=date(2026, 12, 22),
    )

    cust_reasons = result.cleaning_outcomes["customer_master"].invalid_df["rejection_reasons"].tolist()
    assert "INVALID_DATE:registration_date" in cust_reasons[0]
    assert "OUT_OF_RANGE_DATE:registration_date" in cust_reasons[1]

    acc_reasons = result.cleaning_outcomes["account_master"].invalid_df["rejection_reasons"].iloc[0]
    assert "INVALID_DATE:account_open_date" in acc_reasons


def test_09_invalid_account_types(tmp_path: Path) -> None:
    dirs = _make_dirs(tmp_path)
    _write_baseline_valid_files(dirs["raw"])
    _write_csv(
        dirs["raw"] / "account_master.csv",
        ACCOUNT_HEADERS,
        [
            ["A001", "C001", "Fixed Deposit", "Koramangala Main", "2024-03-01", "Active", "5000"],
        ],
    )

    result = run_master_data_pipeline(
        raw_dir=dirs["raw"],
        cleaned_dir=dirs["cleaned"],
        invalid_dir=dirs["invalid"],
        reports_dir=dirs["reports"],
        max_date=date(2026, 12, 22),
    )

    acc_out = result.cleaning_outcomes["account_master"]
    assert acc_out.clean_rows == 0
    assert "INVALID_ACCOUNT_TYPE" in acc_out.invalid_df["rejection_reasons"].iloc[0]


def test_10_invalid_account_status(tmp_path: Path) -> None:
    dirs = _make_dirs(tmp_path)
    _write_baseline_valid_files(dirs["raw"])
    _write_csv(
        dirs["raw"] / "account_master.csv",
        ACCOUNT_HEADERS,
        [
            ["A001", "C001", "Savings", "Koramangala Main", "2024-03-01", "Closed", "5000"],
        ],
    )

    result = run_master_data_pipeline(
        raw_dir=dirs["raw"],
        cleaned_dir=dirs["cleaned"],
        invalid_dir=dirs["invalid"],
        reports_dir=dirs["reports"],
        max_date=date(2026, 12, 22),
    )

    acc_out = result.cleaning_outcomes["account_master"]
    assert acc_out.clean_rows == 0
    assert "INVALID_ACCOUNT_STATUS" in acc_out.invalid_df["rejection_reasons"].iloc[0]


def test_11_invalid_numeric_balances_and_negative_balance_review(tmp_path: Path) -> None:
    dirs = _make_dirs(tmp_path)
    _write_baseline_valid_files(dirs["raw"])
    _write_csv(
        dirs["raw"] / "account_master.csv",
        ACCOUNT_HEADERS,
        [
            ["A001", "C001", "Savings", "Koramangala Main", "2024-03-01", "Active", "not_a_number"],
            ["A002", "C002", "Current", "Fort Mumbai", "2024-04-05", "Active", "-2500.75"],
        ],
    )

    result = run_master_data_pipeline(
        raw_dir=dirs["raw"],
        cleaned_dir=dirs["cleaned"],
        invalid_dir=dirs["invalid"],
        reports_dir=dirs["reports"],
        max_date=date(2026, 12, 22),
    )

    acc_out = result.cleaning_outcomes["account_master"]
    # A001 rejected for non-numeric balance; A002 retained in clean with review flag.
    assert acc_out.invalid_rows == 1
    assert "INVALID_NUMERIC_BALANCE" in acc_out.invalid_df["rejection_reasons"].iloc[0]
    assert acc_out.clean_rows == 1
    assert acc_out.clean_df["account_id"].iloc[0] == "A002"
    assert acc_out.clean_df["available_balance"].iloc[0] == "-2500.75"
    assert acc_out.negative_balance_review_count == 1

    val_df = pd.read_csv(dirs["reports"] / "master_data_validation_report.csv")
    assert "NEGATIVE_BALANCE_OVERDRAFT_REVIEW" in val_df["rule_or_issue"].values


def test_12_missing_customer_references(tmp_path: Path) -> None:
    dirs = _make_dirs(tmp_path)
    _write_baseline_valid_files(dirs["raw"])
    _write_csv(
        dirs["raw"] / "account_master.csv",
        ACCOUNT_HEADERS,
        [
            ["A099", "C999", "Savings", "Koramangala Main", "2024-03-01", "Active", "1000"],
        ],
    )

    result = run_master_data_pipeline(
        raw_dir=dirs["raw"],
        cleaned_dir=dirs["cleaned"],
        invalid_dir=dirs["invalid"],
        reports_dir=dirs["reports"],
        max_date=date(2026, 12, 22),
    )

    acc_out = result.cleaning_outcomes["account_master"]
    assert acc_out.clean_rows == 0
    assert acc_out.referential_integrity_rejected == 1
    assert "MISSING_CUSTOMER_REFERENCE" in acc_out.invalid_df["rejection_reasons"].iloc[0]

    ri_df = pd.read_csv(dirs["reports"] / "referential_integrity_report.csv")
    assert "MISSING_CUSTOMER_REFERENCE" in ri_df["issue_type"].values


def test_13_missing_branch_references(tmp_path: Path) -> None:
    dirs = _make_dirs(tmp_path)
    _write_baseline_valid_files(dirs["raw"])
    _write_csv(
        dirs["raw"] / "account_master.csv",
        ACCOUNT_HEADERS,
        [
            ["A099", "C001", "Savings", "Nonexistent Branch", "2024-03-01", "Active", "1000"],
        ],
    )

    result = run_master_data_pipeline(
        raw_dir=dirs["raw"],
        cleaned_dir=dirs["cleaned"],
        invalid_dir=dirs["invalid"],
        reports_dir=dirs["reports"],
        max_date=date(2026, 12, 22),
    )

    acc_out = result.cleaning_outcomes["account_master"]
    assert acc_out.clean_rows == 0
    assert acc_out.referential_integrity_rejected == 1
    assert "MISSING_BRANCH_REFERENCE" in acc_out.invalid_df["rejection_reasons"].iloc[0]

    ri_df = pd.read_csv(dirs["reports"] / "referential_integrity_report.csv")
    assert "MISSING_BRANCH_REFERENCE" in ri_df["issue_type"].values


def test_14_conflicting_branch_names(tmp_path: Path) -> None:
    dirs = _make_dirs(tmp_path)
    _write_baseline_valid_files(dirs["raw"])
    _write_csv(
        dirs["raw"] / "branch_master.csv",
        BRANCH_HEADERS,
        [
            ["B001", "Koramangala Main", "Bengaluru", "KA", "Suresh Rao"],
            ["B003", "  koramangala   main ", "Bengaluru", "KA", "Kiran Rao"],
            ["B002", "Fort Mumbai", "Mumbai", "MH", "Meera Nair"],
        ],
    )

    result = run_master_data_pipeline(
        raw_dir=dirs["raw"],
        cleaned_dir=dirs["cleaned"],
        invalid_dir=dirs["invalid"],
        reports_dir=dirs["reports"],
        max_date=date(2026, 12, 22),
    )

    branch_out = result.cleaning_outcomes["branch_master"]
    assert branch_out.clean_df["branch_id"].tolist() == ["B002"]
    assert branch_out.invalid_rows == 2
    assert all(
        "CONFLICTING_BRANCH_NAME" in reason
        for reason in branch_out.invalid_df["rejection_reasons"].tolist()
    )

    # A001 references Koramangala Main -> must be rejected as ambiguous.
    acc_out = result.cleaning_outcomes["account_master"]
    assert acc_out.clean_df["account_id"].tolist() == ["A002"]
    a001_reason = acc_out.invalid_df.loc[
        acc_out.invalid_df["account_id"] == "A001", "rejection_reasons"
    ].iloc[0]
    assert "AMBIGUOUS_BRANCH_REFERENCE" in a001_reason


def test_15_valid_records_standardization(tmp_path: Path) -> None:
    dirs = _make_dirs(tmp_path)
    _write_baseline_valid_files(dirs["raw"])

    result = run_master_data_pipeline(
        raw_dir=dirs["raw"],
        cleaned_dir=dirs["cleaned"],
        invalid_dir=dirs["invalid"],
        reports_dir=dirs["reports"],
        max_date=date(2026, 12, 22),
    )

    cust_df = pd.read_csv(dirs["cleaned"] / "clean_customers.csv", dtype=str)
    assert len(cust_df) == 2
    assert cust_df.loc[0, "customer_name"] == "Ananya Sharma"
    assert cust_df.loc[0, "email"] == "ananya.sharma@example.com"
    assert cust_df.loc[0, "phone_number"] == "+919876543210"
    assert cust_df.loc[0, "city"] == "Bengaluru"
    assert cust_df.loc[0, "state"] == "Karnataka"
    assert cust_df.loc[0, "registration_date"] == "2024-01-15"

    acc_df = pd.read_csv(dirs["cleaned"] / "clean_accounts.csv", dtype=str)
    assert len(acc_df) == 2
    assert acc_df.loc[0, "account_type"] == "Savings"
    assert acc_df.loc[0, "account_status"] == "Active"
    assert acc_df.loc[1, "account_type"] == "Current"
    assert acc_df.loc[1, "account_status"] == "Inactive"
    assert acc_df.loc[1, "branch_name"] == "Fort Mumbai"

    branch_df = pd.read_csv(dirs["cleaned"] / "clean_branches.csv", dtype=str)
    assert len(branch_df) == 2
    assert branch_df.loc[0, "branch_name"] == "Koramangala Main"
    assert branch_df.loc[0, "state"] == "Karnataka"
    assert branch_df.loc[0, "branch_manager"] == "Suresh Rao"


def test_16_record_count_reconciliation_and_cli_modes(tmp_path: Path) -> None:
    dirs = _make_dirs(tmp_path)
    _write_baseline_valid_files(dirs["raw"])
    # Add extra invalid customer + invalid account to verify mixed reconciliation.
    _write_csv(
        dirs["raw"] / "customer_master.csv",
        CUSTOMER_HEADERS,
        [
            ["C001", "Ananya Sharma", "ananya@example.com", "9876543210", "Bengaluru", "KA", "2024-01-15"],
            ["C002", "Rohan Verma", "rohan@example.org", "9123456789", "Mumbai", "MH", "2024-02-20"],
            ["C003", "Bad Customer", "bad-email", "123", "Delhi", "DL", "bad-date"],
        ],
    )
    _write_csv(
        dirs["raw"] / "account_master.csv",
        ACCOUNT_HEADERS,
        [
            ["A001", "C001", "Savings", "Koramangala Main", "2024-03-01", "Active", "15000.50"],
            ["A002", "C002", "Current", "Fort Mumbai", "2024-04-05", "Blocked", "-100.00"],
            ["A003", "C003", "Savings", "Fort Mumbai", "2024-04-06", "Active", "500.00"],
            ["A004", "C999", "Loan", "Missing Branch", "2024-04-07", "Closed", "abc"],
        ],
    )

    raw_customer_bytes = (dirs["raw"] / "customer_master.csv").read_bytes()

    # Dry-run writes nothing.
    dry_code = clean_main(
        [
            "--raw-dir", str(dirs["raw"]),
            "--cleaned-dir", str(dirs["cleaned"]),
            "--invalid-dir", str(dirs["invalid"]),
            "--reports-dir", str(dirs["reports"]),
            "--dry-run",
        ]
    )
    assert dry_code == 0
    assert list(dirs["cleaned"].iterdir()) == []
    assert list(dirs["reports"].iterdir()) == []

    # Inspect-only writes only the 3 inspection reports.
    inspect_code = clean_main(
        [
            "--inspect-only",
            "--raw-dir", str(dirs["raw"]),
            "--cleaned-dir", str(dirs["cleaned"]),
            "--invalid-dir", str(dirs["invalid"]),
            "--reports-dir", str(dirs["reports"]),
        ]
    )
    assert inspect_code == 0
    assert (dirs["reports"] / "master_data_schema_report.csv").is_file()
    assert not (dirs["cleaned"] / "clean_customers.csv").is_file()

    # Standalone inspect_master_data CLI still works cleanly.
    standalone_code = inspect_main(
        [
            "--raw-dir", str(dirs["raw"]),
            "--reports-dir", str(dirs["reports"]),
            "--dry-run",
        ]
    )
    assert standalone_code == 0

    # Full clean CLI writes all 12 outputs and reconciles exact counts.
    clean_code = clean_main(
        [
            "--raw-dir", str(dirs["raw"]),
            "--cleaned-dir", str(dirs["cleaned"]),
            "--invalid-dir", str(dirs["invalid"]),
            "--reports-dir", str(dirs["reports"]),
        ]
    )
    assert clean_code == 0

    summary_df = pd.read_csv(dirs["reports"] / "master_data_processing_summary.csv")
    assert len(summary_df) == 3
    for _, row in summary_df.iterrows():
        assert int(row["raw_rows"]) == int(row["clean_rows"]) + int(row["invalid_rows"])
        assert int(row["reconciliation_diff"]) == 0
        assert bool(row["reconciliation_passed"]) is True

    # Input raw CSV bytes must remain strictly untouched.
    assert (dirs["raw"] / "customer_master.csv").read_bytes() == raw_customer_bytes


def test_17_savings_negative_balance_and_currency_formats(tmp_path: Path) -> None:
    dirs = _make_dirs(tmp_path)
    _write_baseline_valid_files(dirs["raw"])
    _write_csv(
        dirs["raw"] / "account_master.csv",
        ACCOUNT_HEADERS,
        [
            ["A001", "C001", "Savings", "Koramangala Main", "2024-03-01", "Active", "-150.25"],
            ["A002", "C002", "Current", "Fort Mumbai", "2024-04-05", "Active", "INR 12,500.50"],
        ],
    )

    result = run_master_data_pipeline(
        raw_dir=dirs["raw"],
        cleaned_dir=dirs["cleaned"],
        invalid_dir=dirs["invalid"],
        reports_dir=dirs["reports"],
        max_date=date(2026, 12, 22),
    )

    acc_out = result.cleaning_outcomes["account_master"]
    assert acc_out.clean_rows == 2
    assert acc_out.invalid_rows == 0
    assert acc_out.negative_balance_review_count == 1
    assert acc_out.clean_df["available_balance"].tolist() == ["-150.25", "12500.50"]

    val_df = pd.read_csv(dirs["reports"] / "master_data_validation_report.csv")
    assert "NEGATIVE_BALANCE_REVIEW" in val_df["rule_or_issue"].values


def test_18_rejected_customer_and_branch_references(tmp_path: Path) -> None:
    dirs = _make_dirs(tmp_path)
    _write_csv(
        dirs["raw"] / "customer_master.csv",
        CUSTOMER_HEADERS,
        [
            ["C001", "Bad Customer", "invalid-email", "9876543210", "Pune", "MH", "2024-01-15"],
        ],
    )
    _write_csv(
        dirs["raw"] / "branch_master.csv",
        BRANCH_HEADERS,
        [
            ["B001", "Fort Mumbai", "Mumbai", "MH", ""],
        ],
    )
    _write_csv(
        dirs["raw"] / "account_master.csv",
        ACCOUNT_HEADERS,
        [
            ["A001", "C001", "Savings", "Fort Mumbai", "2024-03-01", "Active", "1000.00"],
        ],
    )

    result = run_master_data_pipeline(
        raw_dir=dirs["raw"],
        cleaned_dir=dirs["cleaned"],
        invalid_dir=dirs["invalid"],
        reports_dir=dirs["reports"],
        max_date=date(2026, 12, 22),
    )

    acc_out = result.cleaning_outcomes["account_master"]
    assert acc_out.clean_rows == 0
    assert acc_out.invalid_rows == 1
    reason = acc_out.invalid_df["rejection_reasons"].iloc[0]
    assert "REJECTED_CUSTOMER_REFERENCE" in reason
    assert "REJECTED_BRANCH_REFERENCE" in reason


def test_19_incorrect_schema_and_ragged_rows_preservation(tmp_path: Path) -> None:
    dirs = _make_dirs(tmp_path)
    _write_baseline_valid_files(dirs["raw"])
    # Missing 'email' column + ragged extra cell on row 1.
    _write_csv(
        dirs["raw"] / "customer_master.csv",
        ["customer_id", "customer_name", "phone_number", "city", "state", "registration_date"],
        [
            ["C001", "Ananya Sharma", "9876543210", "Bengaluru", "KA", "2024-01-15", "extra_cell"],
        ],
    )

    result = run_master_data_pipeline(
        raw_dir=dirs["raw"],
        cleaned_dir=dirs["cleaned"],
        invalid_dir=dirs["invalid"],
        reports_dir=dirs["reports"],
        max_date=date(2026, 12, 22),
    )

    schema_df = pd.read_csv(dirs["reports"] / "master_data_schema_report.csv")
    cust_schema = schema_df.loc[schema_df["dataset_name"] == "Customer Master"].iloc[0]
    assert cust_schema["status"] == "INCORRECT_COLUMNS"
    assert int(cust_schema["malformed_row_count"]) == 1

    cust_out = result.cleaning_outcomes["customer_master"]
    assert cust_out.raw_rows == 1
    assert cust_out.clean_rows == 0
    assert cust_out.invalid_rows == 1
    assert cust_out.reconciliation_passed
    assert "SCHEMA_MISSING_COLUMN:email" in cust_out.invalid_df["rejection_reasons"].iloc[0]
