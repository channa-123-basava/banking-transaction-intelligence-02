"""Master data cleaning, relationship validation, and CLI pipeline (Member 1).

Reads raw Customer, Account, and Branch Master CSV files from `data/raw/`,
runs inspection checks via `inspect_master_data`, applies domain validation and
standardization rules using Pandas, validates cross-dataset referential
integrity, writes cleaned, rejected, and report CSV outputs, and preserves all
original raw files untouched.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path
import sys
from typing import Any, Callable, Optional

import pandas as pd

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from member1_master_data.config import (
    DATASET_SPEC_MAP,
    DATASET_SPECS,
    DEFAULT_CLEANED_DIR,
    DEFAULT_INVALID_DIR,
    DEFAULT_RAW_DIR,
    DEFAULT_REPORTS_DIR,
    DatasetSpec,
)
from member1_master_data.inspect_master_data import (
    DatasetInspectionResult,
    generate_reports as generate_inspection_reports,
    inspect_all_datasets,
    print_terminal_summary as print_inspection_summary,
    read_csv_safely,
    resolve_dataset_path,
    validate_schema,
    write_csv_report,
)
from member1_master_data.validators import (
    validate_account_record,
    validate_branch_record,
    validate_customer_record,
)


INVALID_METADATA_COLUMNS: tuple[str, ...] = (
    "source_file",
    "source_row_number",
    "record_key",
    "rejection_reasons",
)


@dataclass
class CustomerLookupInfo:
    """Lookup sets produced by Customer Master cleaning for FK validation."""

    available: bool
    valid_customer_ids: set[str]
    conflicting_customer_ids: set[str]
    rejected_customer_ids: set[str]


@dataclass
class BranchLookupInfo:
    """Lookup sets produced by Branch Master cleaning for FK validation."""

    available: bool
    valid_branch_names: set[str]
    conflicting_branch_names: set[str]
    rejected_branch_names: set[str]


@dataclass
class DatasetCleaningOutcome:
    """Outputs and audit counts from cleaning one master dataset."""

    spec: DatasetSpec
    source_file: Path
    file_status: str
    raw_rows: int
    clean_df: pd.DataFrame
    invalid_df: pd.DataFrame
    exact_duplicate_rejected: int
    conflicting_pk_rejected: int
    validation_rejected: int
    referential_integrity_rejected: int
    negative_balance_review_count: int
    validation_report_rows: list[dict[str, Any]]
    ri_report_rows: list[dict[str, Any]]
    notes: str

    @property
    def clean_rows(self) -> int:
        return int(len(self.clean_df))

    @property
    def invalid_rows(self) -> int:
        return int(len(self.invalid_df))

    @property
    def reconciliation_diff(self) -> int:
        return self.raw_rows - (self.clean_rows + self.invalid_rows)

    @property
    def reconciliation_passed(self) -> bool:
        return self.reconciliation_diff == 0


@dataclass
class MasterPipelineResult:
    """Combined results from inspection, cleaning, relationship checks, and reporting."""

    inspection_results: list[DatasetInspectionResult]
    cleaning_outcomes: dict[str, DatasetCleaningOutcome]
    report_paths: dict[str, Path]
    clean_output_paths: dict[str, Path]
    invalid_output_paths: dict[str, Path]
    dry_run: bool
    inspect_only: bool


def _empty_clean_df(spec: DatasetSpec) -> pd.DataFrame:
    return pd.DataFrame(columns=list(spec.expected_columns))


def _empty_invalid_df(spec: DatasetSpec, extra_columns: Optional[list[str]] = None) -> pd.DataFrame:
    cols = list(INVALID_METADATA_COLUMNS) + list(spec.expected_columns)
    for col in extra_columns or []:
        if col not in cols:
            cols.append(col)
    return pd.DataFrame(columns=cols)


def _load_dataset_records(
    spec: DatasetSpec,
    raw_dir: Path,
    override_path: Optional[Path] = None,
) -> tuple[Path, str, list[str], list[dict[str, str]], list[str], str]:
    """Load raw CSV rows into safe dictionaries without altering the input file."""
    file_path, exists, path_note = resolve_dataset_path(raw_dir, spec, override_path)
    if not exists:
        return file_path, "MISSING_FILE", [], [], list(spec.expected_columns), path_note

    headers, _raw_tuples, normalized_rows, malformed_count, read_status, read_note = (
        read_csv_safely(file_path)
    )
    if read_status in {"MISSING_FILE", "EMPTY_FILE", "READ_ERROR"}:
        combined_note = " ".join(p for p in (path_note, read_note) if p).strip()
        return file_path, read_status, [], [], list(spec.expected_columns), combined_note

    missing_cols, extra_cols, _schema_match, schema_status, schema_note = validate_schema(
        headers, spec
    )
    if read_status == "NO_DATA_ROWS":
        final_status = "NO_DATA_ROWS"
    elif schema_status != "OK":
        final_status = schema_status
    else:
        final_status = "OK"

    note_parts = [path_note, read_note, schema_note]
    if malformed_count > 0:
        note_parts.append(
            f"{malformed_count} row(s) did not match header column count ({len(headers)})."
        )
    combined_note = " ".join(p for p in note_parts if p).strip()

    # Build a DataFrame first so Pandas handles string normalization cleanly, while
    # keeping first-occurrence column mapping safe even when duplicate headers exist.
    col_index_map: dict[str, int] = {}
    for idx, col_name in enumerate(headers):
        col_index_map.setdefault(col_name, idx)

    raw_records: list[dict[str, str]] = []
    for row in normalized_rows:
        record: dict[str, str] = {}
        for expected_col in spec.expected_columns:
            idx = col_index_map.get(expected_col)
            record[expected_col] = row[idx] if idx is not None else ""
        for extra_col in extra_cols:
            idx = col_index_map.get(extra_col)
            record[extra_col] = row[idx] if idx is not None else ""
        raw_records.append(record)

    return file_path, final_status, extra_cols, raw_records, missing_cols, combined_note


def _build_rule_summary_rows(
    dataset_name: str,
    file_status: str,
    total_rows: int,
    rule_failure_counts: dict[str, int],
    rule_review_counts: dict[str, int],
    tracked_rules: tuple[tuple[str, str, str], ...],
) -> list[dict[str, Any]]:
    """Build consistent rule-level validation summary rows for reporting."""
    rows: list[dict[str, Any]] = []
    for rule_code, severity, description in tracked_rules:
        failed = rule_failure_counts.get(rule_code, 0)
        review = rule_review_counts.get(rule_code, 0)
        passed = max(total_rows - failed - review, 0)
        rows.append(
            {
                "dataset_name": dataset_name,
                "file_status": file_status,
                "record_scope": "RULE_SUMMARY",
                "source_row_number": "",
                "record_key": "",
                "rule_or_issue": rule_code,
                "disposition": "SUMMARY",
                "records_evaluated": total_rows,
                "passed_count": passed,
                "failed_count": failed,
                "review_count": review,
                "details": description,
            }
        )
    return rows


def _finalize_dataset_frames(
    spec: DatasetSpec,
    file_path: Path,
    file_status: str,
    extra_cols: list[str],
    raw_records: list[dict[str, str]],
    prepared_rows: list[dict[str, Any]],
    tracked_rules: tuple[tuple[str, str, str], ...],
    ri_report_rows: list[dict[str, Any]],
    notes: str,
) -> DatasetCleaningOutcome:
    """Partition prepared records into clean and invalid DataFrames with full reconciliation."""
    clean_records: list[dict[str, Any]] = []
    invalid_records: list[dict[str, Any]] = []
    validation_audit_rows: list[dict[str, Any]] = []
    rule_failure_counts: dict[str, int] = defaultdict(int)
    rule_review_counts: dict[str, int] = defaultdict(int)

    exact_dup_rejected = 0
    conflicting_pk_rejected = 0
    validation_rejected = 0
    ri_rejected = 0
    negative_balance_review_count = 0

    for item in prepared_rows:
        row_num: int = item["source_row_number"]
        raw_row: dict[str, str] = item["raw_row"]
        cleaned_row: dict[str, Any] = item["cleaned_row"]
        reasons: list[str] = list(dict.fromkeys(item["reasons"]))
        review_flag: str = item.get("review_flag", "")
        pk_value = str(cleaned_row.get(spec.primary_key, ""))

        for reason in reasons:
            rule_bucket = reason.split(":", 1)[0]
            rule_failure_counts[rule_bucket] += 1

        if review_flag:
            rule_review_counts["NEGATIVE_BALANCE_REVIEW"] += 1
            negative_balance_review_count += 1
            validation_audit_rows.append(
                {
                    "dataset_name": spec.display_name,
                    "file_status": file_status,
                    "record_scope": "RECORD_AUDIT",
                    "source_row_number": row_num,
                    "record_key": pk_value,
                    "rule_or_issue": review_flag,
                    "disposition": "REVIEW_REQUIRED" if not reasons else "REJECTED_WITH_REVIEW",
                    "records_evaluated": 1,
                    "passed_count": 0,
                    "failed_count": 1 if reasons else 0,
                    "review_count": 1,
                    "details": (
                        f"Negative available_balance ({cleaned_row.get('account_type') or 'Unknown'}) "
                        "flagged for domain review rather than automatic rejection."
                    ),
                }
            )

        if not reasons:
            clean_records.append(cleaned_row)
            continue

        # Categorize primary rejection drivers while preserving all reasons on the row.
        if "EXACT_DUPLICATE_ROW" in reasons:
            exact_dup_rejected += 1
        if any(r.startswith("CONFLICTING_DUPLICATE_") or r == "CONFLICTING_BRANCH_NAME" for r in reasons):
            conflicting_pk_rejected += 1
        if any(r.endswith("_REFERENCE") for r in reasons):
            ri_rejected += 1
        if any(
            not r.startswith("EXACT_DUPLICATE")
            and not r.startswith("CONFLICTING_")
            and not r.endswith("_REFERENCE")
            for r in reasons
        ):
            validation_rejected += 1

        invalid_entry: dict[str, Any] = {
            "source_file": file_path.name,
            "source_row_number": row_num,
            "record_key": pk_value,
            "rejection_reasons": "; ".join(reasons),
        }
        for col in spec.expected_columns:
            invalid_entry[col] = raw_row.get(col, "")
        for col in extra_cols:
            invalid_entry[col] = raw_row.get(col, "")
        invalid_records.append(invalid_entry)

        validation_audit_rows.append(
            {
                "dataset_name": spec.display_name,
                "file_status": file_status,
                "record_scope": "RECORD_AUDIT",
                "source_row_number": row_num,
                "record_key": pk_value,
                "rule_or_issue": "; ".join(reasons),
                "disposition": "REJECTED",
                "records_evaluated": 1,
                "passed_count": 0,
                "failed_count": 1,
                "review_count": 0,
                "details": f"Rejected row {row_num} from {file_path.name}.",
            }
        )

    clean_df = (
        pd.DataFrame(clean_records, columns=list(spec.expected_columns))
        if clean_records
        else _empty_clean_df(spec)
    )
    invalid_cols = list(INVALID_METADATA_COLUMNS) + list(spec.expected_columns)
    for col in extra_cols:
        if col not in invalid_cols:
            invalid_cols.append(col)
    invalid_df = (
        pd.DataFrame(invalid_records, columns=invalid_cols)
        if invalid_records
        else _empty_invalid_df(spec, extra_cols)
    )

    summary_rows = _build_rule_summary_rows(
        spec.display_name,
        file_status,
        len(raw_records),
        rule_failure_counts,
        rule_review_counts,
        tracked_rules,
    )

    return DatasetCleaningOutcome(
        spec=spec,
        source_file=file_path,
        file_status=file_status,
        raw_rows=len(raw_records),
        clean_df=clean_df,
        invalid_df=invalid_df,
        exact_duplicate_rejected=exact_dup_rejected,
        conflicting_pk_rejected=conflicting_pk_rejected,
        validation_rejected=validation_rejected,
        referential_integrity_rejected=ri_rejected,
        negative_balance_review_count=negative_balance_review_count,
        validation_report_rows=summary_rows + validation_audit_rows,
        ri_report_rows=ri_report_rows,
        notes=notes,
    )


def _apply_duplicate_and_conflict_checks(
    spec: DatasetSpec,
    prepared_rows: list[dict[str, Any]],
    pk_conflict_code: str,
    relationship_name: str,
) -> tuple[set[str], list[dict[str, Any]]]:
    """Detect exact duplicates and conflicting duplicate primary keys across rows.

    When multiple rows share the same primary key with differing attributes, ALL
    rows for that key are rejected so no conflicting record is arbitrarily chosen.
    """
    pk_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in prepared_rows:
        cleaned_row = item["cleaned_row"]
        signature = tuple(str(cleaned_row[col]) for col in spec.expected_columns)
        item["signature"] = signature
        pk_val = str(cleaned_row.get(spec.primary_key, ""))
        if pk_val:
            pk_groups[pk_val].append(item)

    conflicting_pks: set[str] = set()
    ri_rows: list[dict[str, Any]] = []

    for pk_val, group in pk_groups.items():
        distinct_sigs = {item["signature"] for item in group}
        if len(distinct_sigs) > 1:
            conflicting_pks.add(pk_val)
            row_nums = [str(item["source_row_number"]) for item in group]
            for item in group:
                item["reasons"].append(pk_conflict_code)
            ri_rows.append(
                {
                    "relationship_name": relationship_name,
                    "issue_type": pk_conflict_code,
                    "source_dataset": spec.display_name,
                    "source_row_number": "|".join(row_nums),
                    "source_record_id": pk_val,
                    "referenced_dataset": spec.display_name,
                    "referenced_key": pk_val,
                    "disposition": "REJECTED_ALL_CONFLICTING",
                    "details": (
                        f"Primary key '{pk_val}' has {len(distinct_sigs)} conflicting "
                        f"definitions across rows {', '.join(row_nums)}; none selected."
                    ),
                }
            )

    seen_signatures: set[tuple[str, ...]] = set()
    for item in prepared_rows:
        sig = item["signature"]
        if sig in seen_signatures:
            item["reasons"].append("EXACT_DUPLICATE_ROW")
        else:
            seen_signatures.add(sig)

    return conflicting_pks, ri_rows


def _prepare_rows(
    spec: DatasetSpec,
    raw_records: list[dict[str, str]],
    missing_cols: list[str],
    validator_fn: Callable[[dict[str, str]], tuple[dict[str, Any], list[str], str]],
) -> list[dict[str, Any]]:
    """Standardize and validate all rows for a dataset with schema-missing safeguards."""
    schema_reasons = [f"SCHEMA_MISSING_COLUMN:{col}" for col in missing_cols]
    prepared: list[dict[str, Any]] = []
    for idx, raw_row in enumerate(raw_records, start=1):
        cleaned_row, reasons, review_flag = validator_fn(raw_row)
        combined_reasons = list(reasons)
        for schema_reason in schema_reasons:
            if schema_reason not in combined_reasons:
                combined_reasons.append(schema_reason)
        prepared.append(
            {
                "source_row_number": idx,
                "raw_row": raw_row,
                "cleaned_row": cleaned_row,
                "reasons": combined_reasons,
                "review_flag": review_flag,
            }
        )
    return prepared


def clean_customers(
    raw_dir: Path,
    override_path: Optional[Path] = None,
    max_date: Optional[date] = None,
) -> tuple[DatasetCleaningOutcome, CustomerLookupInfo]:
    """Execute Task 1 cleaning, duplicate checks, and lookup extraction for Customers."""
    spec = DATASET_SPEC_MAP["customer_master"]
    file_path, file_status, extra_cols, raw_records, missing_cols, notes = (
        _load_dataset_records(spec, raw_dir, override_path)
    )

    tracked_rules = (
        ("MISSING_REQUIRED_FIELD", "ERROR", "Required customer field missing."),
        ("INVALID_EMAIL_FORMAT", "ERROR", "Customer email format invalid."),
        ("INVALID_PHONE_NUMBER", "ERROR", "Customer phone number invalid."),
        ("INVALID_DATE", "ERROR", "Registration date unparseable."),
        ("OUT_OF_RANGE_DATE", "ERROR", "Registration date outside allowed range."),
        ("EXACT_DUPLICATE_ROW", "ERROR", "Exact duplicate customer row rejected."),
        (
            "CONFLICTING_DUPLICATE_CUSTOMER_ID",
            "ERROR",
            "Conflicting records sharing same customer_id; all copies rejected.",
        ),
    )

    if file_status in {"MISSING_FILE", "EMPTY_FILE", "READ_ERROR", "NO_DATA_ROWS"}:
        outcome = _finalize_dataset_frames(
            spec,
            file_path,
            file_status,
            extra_cols,
            [],
            [],
            tracked_rules,
            [],
            notes,
        )
        return outcome, CustomerLookupInfo(False, set(), set(), set())

    prepared = _prepare_rows(
        spec,
        raw_records,
        missing_cols,
        lambda row: (*validate_customer_record(row, max_date=max_date), ""),
    )
    conflicting_ids, ri_rows = _apply_duplicate_and_conflict_checks(
        spec,
        prepared,
        "CONFLICTING_DUPLICATE_CUSTOMER_ID",
        "Customer Primary Key Integrity",
    )

    outcome = _finalize_dataset_frames(
        spec,
        file_path,
        file_status,
        extra_cols,
        raw_records,
        prepared,
        tracked_rules,
        ri_rows,
        notes,
    )

    valid_ids = set(outcome.clean_df["customer_id"].tolist()) if not outcome.clean_df.empty else set()
    rejected_ids = {
        str(item["cleaned_row"]["customer_id"])
        for item in prepared
        if item["reasons"] and item["cleaned_row"]["customer_id"]
    } - valid_ids - conflicting_ids

    return outcome, CustomerLookupInfo(True, valid_ids, conflicting_ids, rejected_ids)


def clean_branches(
    raw_dir: Path,
    override_path: Optional[Path] = None,
) -> tuple[DatasetCleaningOutcome, BranchLookupInfo]:
    """Execute Task 3 cleaning, duplicate/ambiguous branch detection, and lookup build."""
    spec = DATASET_SPEC_MAP["branch_master"]
    file_path, file_status, extra_cols, raw_records, missing_cols, notes = (
        _load_dataset_records(spec, raw_dir, override_path)
    )

    tracked_rules = (
        ("MISSING_REQUIRED_FIELD", "ERROR", "Required branch field missing."),
        ("EXACT_DUPLICATE_ROW", "ERROR", "Exact duplicate branch row rejected."),
        (
            "CONFLICTING_DUPLICATE_BRANCH_ID",
            "ERROR",
            "Conflicting records sharing same branch_id; all copies rejected.",
        ),
        (
            "CONFLICTING_BRANCH_NAME",
            "ERROR",
            "Multiple branch_id records share the same standardized branch_name.",
        ),
    )

    if file_status in {"MISSING_FILE", "EMPTY_FILE", "READ_ERROR", "NO_DATA_ROWS"}:
        outcome = _finalize_dataset_frames(
            spec,
            file_path,
            file_status,
            extra_cols,
            [],
            [],
            tracked_rules,
            [],
            notes,
        )
        return outcome, BranchLookupInfo(False, set(), set(), set())

    prepared = _prepare_rows(
        spec,
        raw_records,
        missing_cols,
        lambda row: (*validate_branch_record(row), ""),
    )
    conflicting_branch_ids, ri_rows = _apply_duplicate_and_conflict_checks(
        spec,
        prepared,
        "CONFLICTING_DUPLICATE_BRANCH_ID",
        "Branch Primary Key Integrity",
    )

    # Identify duplicate/ambiguous branch names across distinct branch IDs.
    name_to_ids: dict[str, set[str]] = defaultdict(set)
    name_to_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in prepared:
        b_name = str(item["cleaned_row"].get("branch_name", ""))
        b_id = str(item["cleaned_row"].get("branch_id", ""))
        if b_name:
            name_to_rows[b_name].append(item)
            if b_id:
                name_to_ids[b_name].add(b_id)

    conflicting_branch_names: set[str] = set()
    for b_name, b_ids in name_to_ids.items():
        if len(b_ids) > 1:
            conflicting_branch_names.add(b_name)
            row_nums = [str(item["source_row_number"]) for item in name_to_rows[b_name]]
            for item in name_to_rows[b_name]:
                item["reasons"].append("CONFLICTING_BRANCH_NAME")
            ri_rows.append(
                {
                    "relationship_name": "Branch Name Uniqueness",
                    "issue_type": "AMBIGUOUS_BRANCH_REFERENCE",
                    "source_dataset": spec.display_name,
                    "source_row_number": "|".join(row_nums),
                    "source_record_id": "|".join(sorted(b_ids)),
                    "referenced_dataset": spec.display_name,
                    "referenced_key": b_name,
                    "disposition": "REJECTED_ALL_AMBIGUOUS",
                    "details": (
                        f"Branch name '{b_name}' maps to multiple branch IDs "
                        f"({', '.join(sorted(b_ids))}) across rows {', '.join(row_nums)}."
                    ),
                }
            )

    # Also treat branch names attached to conflicting branch IDs as unavailable/conflicting.
    for item in prepared:
        b_id = str(item["cleaned_row"].get("branch_id", ""))
        b_name = str(item["cleaned_row"].get("branch_name", ""))
        if b_id in conflicting_branch_ids and b_name:
            conflicting_branch_names.add(b_name)

    outcome = _finalize_dataset_frames(
        spec,
        file_path,
        file_status,
        extra_cols,
        raw_records,
        prepared,
        tracked_rules,
        ri_rows,
        notes,
    )

    valid_branch_names = (
        set(outcome.clean_df["branch_name"].tolist()) if not outcome.clean_df.empty else set()
    )
    rejected_branch_names = {
        str(item["cleaned_row"]["branch_name"])
        for item in prepared
        if item["reasons"] and item["cleaned_row"]["branch_name"]
    } - valid_branch_names - conflicting_branch_names

    return outcome, BranchLookupInfo(
        True,
        valid_branch_names,
        conflicting_branch_names,
        rejected_branch_names,
    )


def clean_accounts(
    raw_dir: Path,
    customer_lookup: CustomerLookupInfo,
    branch_lookup: BranchLookupInfo,
    override_path: Optional[Path] = None,
    max_date: Optional[date] = None,
) -> DatasetCleaningOutcome:
    """Execute Task 2 cleaning and Task 4 Customer/Branch relationship checks."""
    spec = DATASET_SPEC_MAP["account_master"]
    file_path, file_status, extra_cols, raw_records, missing_cols, notes = (
        _load_dataset_records(spec, raw_dir, override_path)
    )

    tracked_rules = (
        ("MISSING_REQUIRED_FIELD", "ERROR", "Required account field missing."),
        ("MISSING_CUSTOMER_ID", "ERROR", "Account missing customer_id."),
        ("INVALID_ACCOUNT_TYPE", "ERROR", "Account type must be Savings or Current."),
        ("INVALID_ACCOUNT_STATUS", "ERROR", "Account status must be Active, Inactive, or Blocked."),
        ("INVALID_DATE", "ERROR", "Account open date unparseable."),
        ("OUT_OF_RANGE_DATE", "ERROR", "Account open date outside allowed range."),
        ("INVALID_NUMERIC_BALANCE", "ERROR", "Available balance must be numeric."),
        (
            "NEGATIVE_BALANCE_REVIEW",
            "REVIEW",
            "Negative numeric balances retained for domain review when otherwise valid.",
        ),
        ("EXACT_DUPLICATE_ROW", "ERROR", "Exact duplicate account row rejected."),
        (
            "CONFLICTING_DUPLICATE_ACCOUNT_ID",
            "ERROR",
            "Conflicting records sharing same account_id; all copies rejected.",
        ),
        ("MISSING_CUSTOMER_REFERENCE", "ERROR", "Account references missing customer_id."),
        ("CONFLICTING_CUSTOMER_REFERENCE", "ERROR", "Account references conflicting customer_id."),
        ("REJECTED_CUSTOMER_REFERENCE", "ERROR", "Account references rejected customer record."),
        ("MISSING_BRANCH_REFERENCE", "ERROR", "Account references missing branch_name."),
        ("AMBIGUOUS_BRANCH_REFERENCE", "ERROR", "Account references ambiguous/conflicting branch."),
        ("REJECTED_BRANCH_REFERENCE", "ERROR", "Account references rejected branch record."),
    )

    if file_status in {"MISSING_FILE", "EMPTY_FILE", "READ_ERROR", "NO_DATA_ROWS"}:
        return _finalize_dataset_frames(
            spec,
            file_path,
            file_status,
            extra_cols,
            [],
            [],
            tracked_rules,
            [],
            notes,
        )

    prepared = _prepare_rows(
        spec,
        raw_records,
        missing_cols,
        lambda row: validate_account_record(row, max_date=max_date),
    )
    _conflicting_acc_ids, ri_rows = _apply_duplicate_and_conflict_checks(
        spec,
        prepared,
        "CONFLICTING_DUPLICATE_ACCOUNT_ID",
        "Account Primary Key Integrity",
    )

    # Validate Customer and Branch relationships for every account row.
    for item in prepared:
        row_num = item["source_row_number"]
        cleaned_row = item["cleaned_row"]
        account_id = str(cleaned_row.get("account_id", "")) or f"ROW_{row_num}"
        cust_id = str(cleaned_row.get("customer_id", ""))
        b_name = str(cleaned_row.get("branch_name", ""))

        if cust_id:
            if not customer_lookup.available:
                issue = "MISSING_CUSTOMER_REFERENCE"
                detail = f"Customer Master unavailable; cannot verify customer_id '{cust_id}'."
            elif cust_id in customer_lookup.conflicting_customer_ids:
                issue = "CONFLICTING_CUSTOMER_REFERENCE"
                detail = f"Account references customer_id '{cust_id}' which has conflicting customer records."
            elif cust_id in customer_lookup.rejected_customer_ids:
                issue = "REJECTED_CUSTOMER_REFERENCE"
                detail = f"Account references customer_id '{cust_id}' rejected during Customer cleaning."
            elif cust_id not in customer_lookup.valid_customer_ids:
                issue = "MISSING_CUSTOMER_REFERENCE"
                detail = f"Account references customer_id '{cust_id}' not found in Customer Master."
            else:
                issue = ""
                detail = ""

            if issue:
                item["reasons"].append(issue)
                ri_rows.append(
                    {
                        "relationship_name": "Accounts -> Customers",
                        "issue_type": issue,
                        "source_dataset": spec.display_name,
                        "source_row_number": row_num,
                        "source_record_id": account_id,
                        "referenced_dataset": "Customer Master",
                        "referenced_key": cust_id,
                        "disposition": "REJECTED",
                        "details": detail,
                    }
                )

        if b_name:
            if not branch_lookup.available:
                issue = "MISSING_BRANCH_REFERENCE"
                detail = f"Branch Master unavailable; cannot verify branch_name '{b_name}'."
            elif b_name in branch_lookup.conflicting_branch_names:
                issue = "AMBIGUOUS_BRANCH_REFERENCE"
                detail = f"Account references ambiguous/conflicting branch_name '{b_name}'."
            elif b_name in branch_lookup.rejected_branch_names:
                issue = "REJECTED_BRANCH_REFERENCE"
                detail = f"Account references branch_name '{b_name}' rejected during Branch cleaning."
            elif b_name not in branch_lookup.valid_branch_names:
                issue = "MISSING_BRANCH_REFERENCE"
                detail = f"Account references branch_name '{b_name}' not found in Branch Master."
            else:
                issue = ""
                detail = ""

            if issue:
                item["reasons"].append(issue)
                ri_rows.append(
                    {
                        "relationship_name": "Accounts -> Branches",
                        "issue_type": issue,
                        "source_dataset": spec.display_name,
                        "source_row_number": row_num,
                        "source_record_id": account_id,
                        "referenced_dataset": "Branch Master",
                        "referenced_key": b_name,
                        "disposition": "REJECTED",
                        "details": detail,
                    }
                )

    return _finalize_dataset_frames(
        spec,
        file_path,
        file_status,
        extra_cols,
        raw_records,
        prepared,
        tracked_rules,
        ri_rows,
        notes,
    )


def write_cleaning_outputs(
    outcomes: dict[str, DatasetCleaningOutcome],
    cleaned_dir: Path,
    invalid_dir: Path,
    reports_dir: Path,
) -> tuple[dict[str, Path], dict[str, Path], dict[str, Path]]:
    """Write cleaned datasets, invalid datasets, and Member 1 cleaning reports."""
    cleaned_dir.mkdir(parents=True, exist_ok=True)
    invalid_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    clean_paths: dict[str, Path] = {}
    invalid_paths: dict[str, Path] = {}

    for key, outcome in outcomes.items():
        clean_path = cleaned_dir / outcome.spec.clean_filename
        invalid_path = invalid_dir / outcome.spec.invalid_filename
        outcome.clean_df.to_csv(clean_path, index=False, encoding="utf-8")
        outcome.invalid_df.to_csv(invalid_path, index=False, encoding="utf-8")
        clean_paths[key] = clean_path
        invalid_paths[key] = invalid_path

    validation_report_path = reports_dir / "master_data_validation_report.csv"
    processing_summary_path = reports_dir / "master_data_processing_summary.csv"
    ri_report_path = reports_dir / "referential_integrity_report.csv"

    validation_fields = [
        "dataset_name",
        "file_status",
        "record_scope",
        "source_row_number",
        "record_key",
        "rule_or_issue",
        "disposition",
        "records_evaluated",
        "passed_count",
        "failed_count",
        "review_count",
        "details",
    ]
    validation_rows = [
        row
        for spec in DATASET_SPECS
        for row in outcomes[spec.dataset_key].validation_report_rows
    ]
    write_csv_report(validation_report_path, validation_fields, validation_rows)

    summary_fields = [
        "dataset_name",
        "source_file",
        "file_status",
        "raw_rows",
        "clean_rows",
        "invalid_rows",
        "exact_duplicate_rejected",
        "conflicting_pk_rejected",
        "validation_rejected",
        "referential_integrity_rejected",
        "negative_balance_review_count",
        "reconciliation_diff",
        "reconciliation_passed",
        "clean_output_path",
        "invalid_output_path",
        "notes",
    ]
    summary_rows = [
        {
            "dataset_name": outcomes[spec.dataset_key].spec.display_name,
            "source_file": str(outcomes[spec.dataset_key].source_file),
            "file_status": outcomes[spec.dataset_key].file_status,
            "raw_rows": outcomes[spec.dataset_key].raw_rows,
            "clean_rows": outcomes[spec.dataset_key].clean_rows,
            "invalid_rows": outcomes[spec.dataset_key].invalid_rows,
            "exact_duplicate_rejected": outcomes[spec.dataset_key].exact_duplicate_rejected,
            "conflicting_pk_rejected": outcomes[spec.dataset_key].conflicting_pk_rejected,
            "validation_rejected": outcomes[spec.dataset_key].validation_rejected,
            "referential_integrity_rejected": outcomes[spec.dataset_key].referential_integrity_rejected,
            "negative_balance_review_count": outcomes[spec.dataset_key].negative_balance_review_count,
            "reconciliation_diff": outcomes[spec.dataset_key].reconciliation_diff,
            "reconciliation_passed": outcomes[spec.dataset_key].reconciliation_passed,
            "clean_output_path": str(clean_paths[spec.dataset_key]),
            "invalid_output_path": str(invalid_paths[spec.dataset_key]),
            "notes": outcomes[spec.dataset_key].notes,
        }
        for spec in DATASET_SPECS
    ]
    write_csv_report(processing_summary_path, summary_fields, summary_rows)

    ri_fields = [
        "relationship_name",
        "issue_type",
        "source_dataset",
        "source_row_number",
        "source_record_id",
        "referenced_dataset",
        "referenced_key",
        "disposition",
        "details",
    ]
    ri_rows = [
        row
        for spec in DATASET_SPECS
        for row in outcomes[spec.dataset_key].ri_report_rows
    ]
    write_csv_report(ri_report_path, ri_fields, ri_rows)

    report_paths = {
        "validation": validation_report_path,
        "summary": processing_summary_path,
        "referential_integrity": ri_report_path,
    }
    return clean_paths, invalid_paths, report_paths


def print_cleaning_summary(result: MasterPipelineResult) -> None:
    """Print privacy-safe cleaning, relationship, and reconciliation summaries."""
    print_inspection_summary(
        result.inspection_results,
        {
            k: v
            for k, v in result.report_paths.items()
            if k in {"schema", "quality", "duplicate"}
        }
        if not result.dry_run
        else None,
    )

    if result.inspect_only:
        print("\nMode: INSPECT ONLY (cleaning skipped).")
        return

    print("\n" + "=" * 72)
    print("BANKING TRANSACTION INTELLIGENCE - MASTER DATA CLEANING SUMMARY")
    print("=" * 72)

    for spec in DATASET_SPECS:
        outcome = result.cleaning_outcomes[spec.dataset_key]
        print(f"\n[{outcome.spec.display_name}]")
        print(f"  Status                 : {outcome.file_status}")
        print(f"  Raw Rows               : {outcome.raw_rows}")
        print(f"  Clean Rows             : {outcome.clean_rows}")
        print(f"  Invalid Rows           : {outcome.invalid_rows}")
        print(f"  Exact Duplicates       : {outcome.exact_duplicate_rejected}")
        print(f"  Conflicting PK / Name  : {outcome.conflicting_pk_rejected}")
        print(f"  Referential Integrity  : {outcome.referential_integrity_rejected}")
        if spec.dataset_key == "account_master":
            print(f"  Negative Bal Review    : {outcome.negative_balance_review_count}")
        print(
            "  Reconciliation         : "
            f"{'PASS' if outcome.reconciliation_passed else 'FAIL'} "
            f"(diff={outcome.reconciliation_diff})"
        )
        if outcome.notes:
            print(f"  Notes                  : {outcome.notes}")

    print("\n" + "-" * 72)
    if result.dry_run:
        print("Dry-run mode enabled: cleaned, invalid, and report CSV files were not written.")
    else:
        print("Cleaned Outputs:")
        for spec in DATASET_SPECS:
            print(f"  - {spec.display_name:<16}: {result.clean_output_paths[spec.dataset_key]}")
        print("Invalid Outputs:")
        for spec in DATASET_SPECS:
            print(f"  - {spec.display_name:<16}: {result.invalid_output_paths[spec.dataset_key]}")
        print("Cleaning & Integrity Reports:")
        for label, key in (
            ("Validation Report", "validation"),
            ("Processing Summary", "summary"),
            ("Referential Integrity", "referential_integrity"),
        ):
            if key in result.report_paths:
                print(f"  - {label:<22}: {result.report_paths[key]}")
    print("=" * 72)


def run_master_data_pipeline(
    raw_dir: Path = DEFAULT_RAW_DIR,
    cleaned_dir: Path = DEFAULT_CLEANED_DIR,
    invalid_dir: Path = DEFAULT_INVALID_DIR,
    reports_dir: Path = DEFAULT_REPORTS_DIR,
    customer_file: Optional[Path] = None,
    account_file: Optional[Path] = None,
    branch_file: Optional[Path] = None,
    inspect_only: bool = False,
    dry_run: bool = False,
    max_date: Optional[date] = None,
) -> MasterPipelineResult:
    """Run Member 1 master data inspection and optional end-to-end cleaning."""
    overrides = {
        "customer_master": customer_file,
        "account_master": account_file,
        "branch_master": branch_file,
    }
    inspection_results = inspect_all_datasets(raw_dir, overrides)

    report_paths: dict[str, Path] = {}
    if not dry_run:
        report_paths.update(generate_inspection_reports(inspection_results, reports_dir))

    if inspect_only:
        return MasterPipelineResult(
            inspection_results=inspection_results,
            cleaning_outcomes={},
            report_paths=report_paths,
            clean_output_paths={},
            invalid_output_paths={},
            dry_run=dry_run,
            inspect_only=True,
        )

    customer_outcome, customer_lookup = clean_customers(
        raw_dir, override_path=customer_file, max_date=max_date
    )
    branch_outcome, branch_lookup = clean_branches(raw_dir, override_path=branch_file)
    account_outcome = clean_accounts(
        raw_dir,
        customer_lookup=customer_lookup,
        branch_lookup=branch_lookup,
        override_path=account_file,
        max_date=max_date,
    )

    outcomes = {
        "customer_master": customer_outcome,
        "account_master": account_outcome,
        "branch_master": branch_outcome,
    }

    clean_paths: dict[str, Path] = {}
    invalid_paths: dict[str, Path] = {}
    if not dry_run:
        clean_paths, invalid_paths, cleaning_reports = write_cleaning_outputs(
            outcomes, cleaned_dir, invalid_dir, reports_dir
        )
        report_paths.update(cleaning_reports)

    return MasterPipelineResult(
        inspection_results=inspection_results,
        cleaning_outcomes=outcomes,
        report_paths=report_paths,
        clean_output_paths=clean_paths,
        invalid_output_paths=invalid_paths,
        dry_run=dry_run,
        inspect_only=False,
    )


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    """Parse CLI arguments for inspection, cleaning, directories, and dry-run mode."""
    parser = argparse.ArgumentParser(
        description="Member 1 CLI for inspecting and cleaning master banking CSV datasets."
    )
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--inspect-only",
        action="store_true",
        help="Run master data inspection and inspection reports only (skip cleaning).",
    )
    mode_group.add_argument(
        "--clean",
        action="store_true",
        help="Inspect and clean Customer, Account, and Branch Master datasets (default).",
    )
    parser.add_argument(
        "--raw-dir",
        type=Path,
        default=DEFAULT_RAW_DIR,
        help="Input directory containing raw master CSV files (default: data/raw).",
    )
    parser.add_argument(
        "--cleaned-dir",
        type=Path,
        default=DEFAULT_CLEANED_DIR,
        help="Output directory for cleaned CSV files (default: data/cleaned).",
    )
    parser.add_argument(
        "--invalid-dir",
        type=Path,
        default=DEFAULT_INVALID_DIR,
        help="Output directory for rejected CSV files (default: data/invalid).",
    )
    parser.add_argument(
        "--reports-dir",
        type=Path,
        default=DEFAULT_REPORTS_DIR,
        help="Output directory for CSV reports (default: data/reports).",
    )
    parser.add_argument(
        "--customer-file",
        type=Path,
        default=None,
        help="Optional explicit path to Customer Master CSV.",
    )
    parser.add_argument(
        "--account-file",
        type=Path,
        default=None,
        help="Optional explicit path to Account Master CSV.",
    )
    parser.add_argument(
        "--branch-file",
        type=Path,
        default=None,
        help="Optional explicit path to Branch Master CSV.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Execute inspection/cleaning and print summary without writing output files.",
    )
    return parser.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    """CLI entry point for Member 1 master data inspection and cleaning."""
    args = parse_args(argv)
    result = run_master_data_pipeline(
        raw_dir=args.raw_dir,
        cleaned_dir=args.cleaned_dir,
        invalid_dir=args.invalid_dir,
        reports_dir=args.reports_dir,
        customer_file=args.customer_file,
        account_file=args.account_file,
        branch_file=args.branch_file,
        inspect_only=args.inspect_only,
        dry_run=args.dry_run,
    )
    print_cleaning_summary(result)

    has_blocking_issue = any(
        res.status in {"MISSING_FILE", "EMPTY_FILE", "READ_ERROR"}
        for res in result.inspection_results
    )
    return 1 if has_blocking_issue else 0


if __name__ == "__main__":
    sys.exit(main())
