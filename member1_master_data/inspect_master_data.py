"""Master data inspection script for Banking Transaction Intelligence (Member 1).

Inspects the Customer Master, Account Master, and Branch Master CSV datasets in
`data/raw/` using Python and Pandas, generating schema, data-quality, and
duplicate summary reports in `data/reports/` without modifying input files or
exposing customer PII.
"""

from __future__ import annotations

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import sys
from typing import Any, Optional

import pandas as pd

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from member1_master_data.config import (
    DATE_FORMATS,
    DATASET_SPECS,
    DEFAULT_RAW_DIR,
    DEFAULT_REPORTS_DIR,
    DatasetSpec,
    ENCODINGS_TO_TRY,
    FLOAT_RE,
    INTEGER_RE,
    MISSING_TOKENS,
    PROJECT_ROOT,
)
from member1_master_data.validators import is_missing_value


@dataclass
class DatasetInspectionResult:
    """Holds all aggregated, privacy-safe inspection results for one master dataset."""

    spec: DatasetSpec
    file_path: Path
    status: str
    row_count: int
    column_count: int
    malformed_row_count: int
    actual_columns: list[str]
    missing_columns: list[str]
    extra_columns: list[str]
    schema_match: bool
    notes: str
    quality_rows: list[dict[str, Any]]
    duplicate_rows: list[dict[str, Any]]


def resolve_dataset_path(
    raw_dir: Path,
    spec: DatasetSpec,
    override_path: Optional[Path] = None,
) -> tuple[Path, bool, str]:
    """Locate the CSV file for a dataset without modifying or creating input files."""
    if override_path is not None:
        if override_path.is_file():
            return override_path, True, "Using explicitly provided file path."
        return override_path, False, f"Provided file does not exist: {override_path}"

    primary_path = raw_dir / spec.primary_filename
    if primary_path.is_file():
        return primary_path, True, ""

    # Check common singular/plural variants only if the canonical filename is absent.
    for alt_name in spec.alternate_filenames:
        alt_path = raw_dir / alt_name
        if alt_path.is_file():
            return alt_path, True, f"Resolved using alternate filename '{alt_name}'."

    return (
        primary_path,
        False,
        f"Missing expected CSV file '{spec.primary_filename}' in {raw_dir}.",
    )


def read_csv_safely(
    file_path: Path,
) -> tuple[list[str], list[tuple[str, ...]], list[list[str]], int, str, str]:
    """Read a CSV file read-only with encoding fallback and empty/error handling.

    Returns:
        (headers, raw_rows, normalized_rows, malformed_row_count, status, note)
    """
    try:
        if not file_path.is_file():
            return [], [], [], 0, "MISSING_FILE", f"File not found: {file_path}"
        if file_path.stat().st_size == 0:
            return [], [], [], 0, "EMPTY_FILE", "CSV file is 0 bytes."
    except OSError as exc:
        return [], [], [], 0, "READ_ERROR", f"Unable to inspect file metadata: {exc}"

    last_decode_error: Optional[Exception] = None
    for encoding in ENCODINGS_TO_TRY:
        try:
            with file_path.open("r", encoding=encoding, newline="") as handle:
                reader = csv.reader(handle)
                all_rows = list(reader)
        except UnicodeDecodeError as exc:
            last_decode_error = exc
            continue
        except (OSError, csv.Error, ValueError) as exc:
            return [], [], [], 0, "READ_ERROR", f"CSV read failed: {exc}"

        # Filter completely blank newline artifacts while keeping explicit empty-cell rows.
        non_blank_lines = [row for row in all_rows if len(row) > 0]
        if not non_blank_lines:
            return [], [], [], 0, "EMPTY_FILE", "CSV file contains only blank lines."

        raw_headers = [col.strip() for col in non_blank_lines[0]]
        if not any(raw_headers):
            return [], [], [], 0, "EMPTY_FILE", "CSV header row is empty."

        data_rows = non_blank_lines[1:]
        raw_row_tuples: list[tuple[str, ...]] = []
        normalized_rows: list[list[str]] = []
        malformed_row_count = 0
        expected_width = len(raw_headers)

        for row in data_rows:
            raw_row_tuples.append(tuple(row))
            if len(row) != expected_width:
                malformed_row_count += 1
            # Pad short rows and slice wide rows so per-column lookups remain safe.
            if len(row) < expected_width:
                normalized_rows.append(row + [""] * (expected_width - len(row)))
            else:
                normalized_rows.append(row[:expected_width])

        encoding_note = (
            f"Decoded with fallback encoding '{encoding}'."
            if encoding != ENCODINGS_TO_TRY[0]
            else ""
        )
        if not data_rows:
            return (
                raw_headers,
                raw_row_tuples,
                normalized_rows,
                malformed_row_count,
                "NO_DATA_ROWS",
                (encoding_note + " CSV contains header only (0 data rows).").strip(),
            )
        return (
            raw_headers,
            raw_row_tuples,
            normalized_rows,
            malformed_row_count,
            "OK",
            encoding_note,
        )

    return (
        [],
        [],
        [],
        0,
        "READ_ERROR",
        f"Failed to decode CSV with encodings {ENCODINGS_TO_TRY}: {last_decode_error}",
    )


def build_dataframe_from_rows(
    headers: list[str],
    normalized_rows: list[list[str]],
) -> pd.DataFrame:
    """Create a string-typed Pandas DataFrame preserving raw values verbatim."""
    if not headers:
        return pd.DataFrame()
    return pd.DataFrame(normalized_rows, columns=headers, dtype=str)


def read_csv_to_dataframe(
    file_path: Path,
) -> tuple[pd.DataFrame, list[str], int, str, str]:
    """Load a CSV file into a string-typed Pandas DataFrame safely."""
    headers, _raw_tuples, normalized_rows, malformed_count, status, note = (
        read_csv_safely(file_path)
    )
    if status in {"MISSING_FILE", "EMPTY_FILE", "READ_ERROR"}:
        return pd.DataFrame(), [], malformed_count, status, note
    df = build_dataframe_from_rows(headers, normalized_rows)
    return df, headers, malformed_count, status, note


def validate_schema(
    actual_columns: list[str],
    spec: DatasetSpec,
) -> tuple[list[str], list[str], bool, str, str]:
    """Compare actual CSV headers against the dataset's expected schema."""
    expected = list(spec.expected_columns)
    expected_set = set(expected)
    actual_set = set(actual_columns)

    missing_columns = [col for col in expected if col not in actual_set]
    extra_columns = [col for col in actual_columns if col not in expected_set]

    header_counts = Counter(actual_columns)
    duplicate_headers = [col for col, count in header_counts.items() if count > 1]

    if actual_columns == expected and not duplicate_headers:
        return missing_columns, extra_columns, True, "OK", ""

    notes: list[str] = []
    if duplicate_headers:
        formatted_dups = [col if col else "<BLANK>" for col in duplicate_headers]
        notes.append(f"Duplicate header names: {', '.join(formatted_dups)}")
    if missing_columns:
        notes.append(f"Missing columns: {', '.join(missing_columns)}")
    if extra_columns:
        formatted_extra = [col if col else "<BLANK>" for col in extra_columns]
        notes.append(f"Unexpected columns: {', '.join(formatted_extra)}")

    if not missing_columns and not extra_columns and not duplicate_headers:
        notes.append("All expected columns are present, but column order differs.")
        return missing_columns, extra_columns, False, "COLUMN_ORDER_MISMATCH", "; ".join(notes)

    return missing_columns, extra_columns, False, "INCORRECT_COLUMNS", "; ".join(notes)


def infer_value_type(value: str) -> str:
    """Infer the primitive type of one non-missing cell value."""
    text = value.strip()
    if text.lower() in {"true", "false"}:
        return "boolean"
    if INTEGER_RE.match(text):
        return "integer"
    if FLOAT_RE.match(text):
        return "float"
    for fmt in DATE_FORMATS:
        try:
            datetime.strptime(text, fmt)
            return "date"
        except ValueError:
            continue
    return "string"


def summarize_column_type(values: list[str]) -> str:
    """Summarize the observed data type across all non-missing values in a column."""
    if not values:
        return "empty"
    observed_types = {infer_value_type(val) for val in values}
    if observed_types == {"integer", "float"}:
        return "float"
    if len(observed_types) == 1:
        return next(iter(observed_types))
    return f"mixed ({', '.join(sorted(observed_types))})"


def inspect_column_quality(
    actual_columns: list[str],
    normalized_rows: list[list[str]],
    spec: DatasetSpec,
    file_status: str,
) -> list[dict[str, Any]]:
    """Compute per-column missing counts, inferred types, and uniqueness metrics via Pandas."""
    df = build_dataframe_from_rows(actual_columns, normalized_rows)
    row_count = len(df)
    expected_set = set(spec.expected_columns)
    id_set = set(spec.id_columns)
    quality_rows: list[dict[str, Any]] = []

    for col_idx, col_name in enumerate(actual_columns):
        series = df.iloc[:, col_idx] if row_count > 0 else pd.Series([], dtype=str)
        raw_col_values = series.tolist()
        non_missing_values = [
            str(val).strip() for val in raw_col_values if not is_missing_value(val)
        ]
        non_missing_count = len(non_missing_values)
        missing_count = row_count - non_missing_count
        missing_pct = round((missing_count / row_count) * 100, 2) if row_count > 0 else 0.0
        inferred_type = summarize_column_type(non_missing_values)
        unique_non_missing = int(pd.Series(non_missing_values, dtype=str).nunique()) if non_missing_values else 0

        quality_rows.append(
            {
                "dataset_name": spec.display_name,
                "file_status": file_status,
                "column_name": col_name,
                "in_expected_schema": col_name in expected_set,
                "is_primary_key": col_name == spec.primary_key,
                "is_id_column": col_name in id_set,
                "row_count": row_count,
                "non_missing_count": non_missing_count,
                "missing_count": missing_count,
                "missing_pct": missing_pct,
                "inferred_data_type": inferred_type,
                "unique_non_missing_count": unique_non_missing,
                "notes": "",
            }
        )

    return quality_rows


def _build_unavailable_quality_rows(
    spec: DatasetSpec,
    status: str,
    note: str,
) -> list[dict[str, Any]]:
    """Create schema-placeholder quality rows when a dataset cannot be read."""
    id_set = set(spec.id_columns)
    return [
        {
            "dataset_name": spec.display_name,
            "file_status": status,
            "column_name": col_name,
            "in_expected_schema": True,
            "is_primary_key": col_name == spec.primary_key,
            "is_id_column": col_name in id_set,
            "row_count": 0,
            "non_missing_count": 0,
            "missing_count": 0,
            "missing_pct": 0.0,
            "inferred_data_type": "unavailable",
            "unique_non_missing_count": 0,
            "notes": note,
        }
        for col_name in spec.expected_columns
    ]


def _summarize_value_duplicates(values: list[str]) -> tuple[int, int, int, int]:
    """Return (unique_count, duplicate_groups, extra_duplicate_rows, total_rows_affected)."""
    counts = Counter(values)
    unique_count = len(counts)
    duplicate_counts = [cnt for cnt in counts.values() if cnt > 1]
    duplicate_groups = len(duplicate_counts)
    extra_duplicate_rows = sum(cnt - 1 for cnt in duplicate_counts)
    total_rows_affected = sum(duplicate_counts)
    return unique_count, duplicate_groups, extra_duplicate_rows, total_rows_affected


def inspect_duplicates(
    actual_columns: list[str],
    raw_row_tuples: list[tuple[str, ...]],
    normalized_rows: list[list[str]],
    spec: DatasetSpec,
    file_status: str,
) -> list[dict[str, Any]]:
    """Analyze exact row duplicates, primary key duplicates, and ID column uniqueness."""
    total_rows = len(raw_row_tuples)
    duplicate_rows: list[dict[str, Any]] = []

    # 1. Exact duplicate rows across all columns.
    row_counts = Counter(raw_row_tuples)
    dup_row_counts = [cnt for cnt in row_counts.values() if cnt > 1]
    duplicate_rows.append(
        {
            "dataset_name": spec.display_name,
            "file_status": file_status,
            "check_type": "EXACT_ROW",
            "target_column": "__ALL_COLUMNS__",
            "is_primary_key": False,
            "total_rows": total_rows,
            "non_missing_count": total_rows,
            "missing_count": 0,
            "unique_count": len(row_counts),
            "duplicate_group_count": len(dup_row_counts),
            "extra_duplicate_rows": sum(cnt - 1 for cnt in dup_row_counts),
            "total_rows_affected": sum(dup_row_counts),
            "notes": "",
        }
    )

    # Map first occurrence of each column name to avoid crashes on incorrect schemas.
    col_index_map: dict[str, int] = {}
    for idx, col_name in enumerate(actual_columns):
        col_index_map.setdefault(col_name, idx)

    # 2. Primary key duplicates and ID column uniqueness counts.
    for id_col in spec.id_columns:
        is_pk = id_col == spec.primary_key
        check_type = "PRIMARY_KEY" if is_pk else "ID_COLUMN"
        if id_col not in col_index_map:
            duplicate_rows.append(
                {
                    "dataset_name": spec.display_name,
                    "file_status": file_status,
                    "check_type": check_type,
                    "target_column": id_col,
                    "is_primary_key": is_pk,
                    "total_rows": total_rows,
                    "non_missing_count": 0,
                    "missing_count": 0,
                    "unique_count": 0,
                    "duplicate_group_count": 0,
                    "extra_duplicate_rows": 0,
                    "total_rows_affected": 0,
                    "notes": f"Expected ID column '{id_col}' not found in CSV header.",
                }
            )
            continue

        col_idx = col_index_map[id_col]
        non_missing_ids = [
            row[col_idx].strip()
            for row in normalized_rows
            if not is_missing_value(row[col_idx])
        ]
        non_missing_count = len(non_missing_ids)
        missing_count = total_rows - non_missing_count
        unique_cnt, dup_groups, extra_dups, affected_rows = _summarize_value_duplicates(
            non_missing_ids
        )
        duplicate_rows.append(
            {
                "dataset_name": spec.display_name,
                "file_status": file_status,
                "check_type": check_type,
                "target_column": id_col,
                "is_primary_key": is_pk,
                "total_rows": total_rows,
                "non_missing_count": non_missing_count,
                "missing_count": missing_count,
                "unique_count": unique_cnt,
                "duplicate_group_count": dup_groups,
                "extra_duplicate_rows": extra_dups,
                "total_rows_affected": affected_rows,
                "notes": "",
            }
        )

    return duplicate_rows


def _build_unavailable_duplicate_rows(
    spec: DatasetSpec,
    status: str,
    note: str,
) -> list[dict[str, Any]]:
    """Create placeholder duplicate rows when a dataset cannot be read."""
    rows: list[dict[str, Any]] = [
        {
            "dataset_name": spec.display_name,
            "file_status": status,
            "check_type": "EXACT_ROW",
            "target_column": "__ALL_COLUMNS__",
            "is_primary_key": False,
            "total_rows": 0,
            "non_missing_count": 0,
            "missing_count": 0,
            "unique_count": 0,
            "duplicate_group_count": 0,
            "extra_duplicate_rows": 0,
            "total_rows_affected": 0,
            "notes": note,
        }
    ]
    for id_col in spec.id_columns:
        is_pk = id_col == spec.primary_key
        rows.append(
            {
                "dataset_name": spec.display_name,
                "file_status": status,
                "check_type": "PRIMARY_KEY" if is_pk else "ID_COLUMN",
                "target_column": id_col,
                "is_primary_key": is_pk,
                "total_rows": 0,
                "non_missing_count": 0,
                "missing_count": 0,
                "unique_count": 0,
                "duplicate_group_count": 0,
                "extra_duplicate_rows": 0,
                "total_rows_affected": 0,
                "notes": note,
            }
        )
    return rows


def inspect_dataset(
    spec: DatasetSpec,
    raw_dir: Path,
    override_path: Optional[Path] = None,
) -> DatasetInspectionResult:
    """Run complete non-destructive inspection for a single master dataset."""
    file_path, exists, path_note = resolve_dataset_path(raw_dir, spec, override_path)
    if not exists:
        return DatasetInspectionResult(
            spec=spec,
            file_path=file_path,
            status="MISSING_FILE",
            row_count=0,
            column_count=0,
            malformed_row_count=0,
            actual_columns=[],
            missing_columns=list(spec.expected_columns),
            extra_columns=[],
            schema_match=False,
            notes=path_note,
            quality_rows=_build_unavailable_quality_rows(spec, "MISSING_FILE", path_note),
            duplicate_rows=_build_unavailable_duplicate_rows(spec, "MISSING_FILE", path_note),
        )

    headers, raw_row_tuples, normalized_rows, malformed_count, read_status, read_note = (
        read_csv_safely(file_path)
    )
    if read_status in {"MISSING_FILE", "EMPTY_FILE", "READ_ERROR"}:
        combined_note = " ".join(part for part in (path_note, read_note) if part).strip()
        return DatasetInspectionResult(
            spec=spec,
            file_path=file_path,
            status=read_status,
            row_count=0,
            column_count=0,
            malformed_row_count=malformed_count,
            actual_columns=[],
            missing_columns=list(spec.expected_columns),
            extra_columns=[],
            schema_match=False,
            notes=combined_note,
            quality_rows=_build_unavailable_quality_rows(spec, read_status, combined_note),
            duplicate_rows=_build_unavailable_duplicate_rows(spec, read_status, combined_note),
        )

    missing_cols, extra_cols, schema_match, schema_status, schema_note = validate_schema(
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
    combined_note = " ".join(part for part in note_parts if part).strip()

    quality_rows = inspect_column_quality(headers, normalized_rows, spec, final_status)
    duplicate_rows = inspect_duplicates(
        headers, raw_row_tuples, normalized_rows, spec, final_status
    )

    return DatasetInspectionResult(
        spec=spec,
        file_path=file_path,
        status=final_status,
        row_count=len(normalized_rows),
        column_count=len(headers),
        malformed_row_count=malformed_count,
        actual_columns=headers,
        missing_columns=missing_cols,
        extra_columns=extra_cols,
        schema_match=schema_match,
        notes=combined_note,
        quality_rows=quality_rows,
        duplicate_rows=duplicate_rows,
    )


def inspect_all_datasets(
    raw_dir: Path = DEFAULT_RAW_DIR,
    overrides: Optional[dict[str, Optional[Path]]] = None,
) -> list[DatasetInspectionResult]:
    """Inspect Customer, Account, and Branch Master datasets in order."""
    override_map = overrides or {}
    return [
        inspect_dataset(spec, raw_dir, override_map.get(spec.dataset_key))
        for spec in DATASET_SPECS
    ]


def write_csv_report(
    report_path: Path,
    fieldnames: list[str],
    rows: list[dict[str, Any]],
) -> None:
    """Write a report table to CSV via Pandas, creating parent directories if needed."""
    report_path.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows, columns=fieldnames)
    df.to_csv(report_path, index=False, encoding="utf-8")


def generate_reports(
    results: list[DatasetInspectionResult],
    reports_dir: Path,
) -> dict[str, Path]:
    """Generate schema, data-quality, and duplicate CSV reports in `data/reports/`."""
    schema_report_path = reports_dir / "master_data_schema_report.csv"
    quality_report_path = reports_dir / "master_data_quality_report.csv"
    duplicate_report_path = reports_dir / "master_data_duplicate_report.csv"

    schema_fields = [
        "dataset_name",
        "file_path",
        "status",
        "row_count",
        "column_count",
        "expected_column_count",
        "schema_match",
        "malformed_row_count",
        "expected_columns",
        "actual_columns",
        "missing_columns",
        "extra_columns",
        "notes",
    ]
    schema_rows = [
        {
            "dataset_name": res.spec.display_name,
            "file_path": str(res.file_path),
            "status": res.status,
            "row_count": res.row_count,
            "column_count": res.column_count,
            "expected_column_count": len(res.spec.expected_columns),
            "schema_match": res.schema_match,
            "malformed_row_count": res.malformed_row_count,
            "expected_columns": "|".join(res.spec.expected_columns),
            "actual_columns": "|".join(res.actual_columns),
            "missing_columns": "|".join(res.missing_columns),
            "extra_columns": "|".join(res.extra_columns),
            "notes": res.notes,
        }
        for res in results
    ]

    quality_fields = [
        "dataset_name",
        "file_status",
        "column_name",
        "in_expected_schema",
        "is_primary_key",
        "is_id_column",
        "row_count",
        "non_missing_count",
        "missing_count",
        "missing_pct",
        "inferred_data_type",
        "unique_non_missing_count",
        "notes",
    ]
    quality_rows = [row for res in results for row in res.quality_rows]

    duplicate_fields = [
        "dataset_name",
        "file_status",
        "check_type",
        "target_column",
        "is_primary_key",
        "total_rows",
        "non_missing_count",
        "missing_count",
        "unique_count",
        "duplicate_group_count",
        "extra_duplicate_rows",
        "total_rows_affected",
        "notes",
    ]
    duplicate_rows = [row for res in results for row in res.duplicate_rows]

    write_csv_report(schema_report_path, schema_fields, schema_rows)
    write_csv_report(quality_report_path, quality_fields, quality_rows)
    write_csv_report(duplicate_report_path, duplicate_fields, duplicate_rows)

    return {
        "schema": schema_report_path,
        "quality": quality_report_path,
        "duplicate": duplicate_report_path,
    }


def print_terminal_summary(
    results: list[DatasetInspectionResult],
    report_paths: Optional[dict[str, Path]],
) -> None:
    """Print an aggregated, privacy-safe inspection summary to stdout."""
    print("=" * 72)
    print("BANKING TRANSACTION INTELLIGENCE - MASTER DATA INSPECTION SUMMARY")
    print("=" * 72)

    missing_files: list[str] = []

    for res in results:
        print(f"\n[{res.spec.display_name}]")
        print(f"  File Path      : {res.file_path}")
        print(f"  Status         : {res.status}")
        print(f"  Rows / Columns : {res.row_count} rows x {res.column_count} columns")
        if res.malformed_row_count > 0:
            print(f"  Malformed Rows : {res.malformed_row_count}")
        if res.notes:
            print(f"  Notes          : {res.notes}")

        if res.status == "MISSING_FILE":
            missing_files.append(str(res.file_path))
            continue

        if res.actual_columns:
            print(f"  Columns        : {', '.join(res.actual_columns)}")
            print(f"  Schema Match   : {'YES' if res.schema_match else 'NO'}")
            if res.missing_columns:
                print(f"  Missing Cols   : {', '.join(res.missing_columns)}")
            if res.extra_columns:
                print(f"  Extra Cols     : {', '.join(res.extra_columns)}")

            print("  Column Quality :")
            print(
                "    {:<22} {:<16} {:<16} {:>10}".format(
                    "Column", "Data Type", "Missing (Pct)", "Unique IDs/Vals"
                )
            )
            print("    " + "-" * 68)
            for col in res.quality_rows:
                missing_str = f"{col['missing_count']} ({col['missing_pct']:.2f}%)"
                print(
                    "    {:<22} {:<16} {:<16} {:>10}".format(
                        str(col["column_name"])[:22],
                        str(col["inferred_data_type"])[:16],
                        missing_str,
                        col["unique_non_missing_count"],
                    )
                )

        print("  Duplicates & IDs:")
        for dup in res.duplicate_rows:
            if dup["check_type"] == "EXACT_ROW":
                print(
                    "    Exact Duplicate Rows : "
                    f"{dup['extra_duplicate_rows']} extra "
                    f"({dup['total_rows_affected']} total rows across "
                    f"{dup['duplicate_group_count']} group(s))"
                )
            else:
                role = "Primary Key" if dup["is_primary_key"] else "ID Column"
                if dup["notes"]:
                    print(f"    {role} ({dup['target_column']}): {dup['notes']}")
                else:
                    print(
                        f"    {role} ({dup['target_column']}): "
                        f"unique={dup['unique_count']}, "
                        f"missing={dup['missing_count']}, "
                        f"dup_groups={dup['duplicate_group_count']}, "
                        f"extra_dups={dup['extra_duplicate_rows']}"
                    )

    print("\n" + "-" * 72)
    if missing_files:
        print("Missing Input Files:")
        for path in missing_files:
            print(f"  - {path}")

    if report_paths is not None:
        print("Generated Reports:")
        print(f"  - Schema Report    : {report_paths['schema']}")
        print(f"  - Quality Report   : {report_paths['quality']}")
        print(f"  - Duplicate Report : {report_paths['duplicate']}")
    else:
        print("Dry-run mode enabled: report files were not written.")
    print("=" * 72)


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    """Parse CLI options for raw/report directories and optional dataset paths."""
    parser = argparse.ArgumentParser(
        description="Inspect Customer, Account, and Branch Master CSV datasets."
    )
    parser.add_argument(
        "--raw-dir",
        type=Path,
        default=DEFAULT_RAW_DIR,
        help="Directory containing raw master CSV files (default: data/raw).",
    )
    parser.add_argument(
        "--reports-dir",
        type=Path,
        default=DEFAULT_REPORTS_DIR,
        help="Directory where inspection CSV reports are written (default: data/reports).",
    )
    parser.add_argument(
        "--customer-file",
        type=Path,
        default=None,
        help="Optional explicit path to the Customer Master CSV.",
    )
    parser.add_argument(
        "--account-file",
        type=Path,
        default=None,
        help="Optional explicit path to the Account Master CSV.",
    )
    parser.add_argument(
        "--branch-file",
        type=Path,
        default=None,
        help="Optional explicit path to the Branch Master CSV.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run inspection and print summary without writing report CSV files.",
    )
    return parser.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    """Entry point for master data inspection."""
    args = parse_args(argv)
    overrides = {
        "customer_master": args.customer_file,
        "account_master": args.account_file,
        "branch_master": args.branch_file,
    }

    results = inspect_all_datasets(args.raw_dir, overrides)

    report_paths: Optional[dict[str, Path]] = None
    if not args.dry_run:
        report_paths = generate_reports(results, args.reports_dir)

    print_terminal_summary(results, report_paths)

    has_blocking_issue = any(
        res.status in {"MISSING_FILE", "EMPTY_FILE", "READ_ERROR"} for res in results
    )
    return 1 if has_blocking_issue else 0


if __name__ == "__main__":
    sys.exit(main())
