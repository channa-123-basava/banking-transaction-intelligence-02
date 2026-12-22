"""Mission 02 – Restartable Transaction ETL Pipeline.

Reproduces and formalizes the 3-stage transaction pipeline over
`Data/Raw/transactions.csv`, separating exact duplicates, incomplete records,
invalid/review records (with explicit negative-amount reversal/refund and
inactive/blocked account classifications), and conflicting/rejected-account
quarantined transactions without silently deleting any records.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


VALID_TX_TYPES = frozenset({"debit", "credit"})
VALID_TX_MODES = frozenset({"upi", "imps", "card", "neft", "atm"})
VALID_TX_STATUSES = frozenset({"success", "failed", "pending"})
VALID_ACCT_STATUSES = frozenset({"active"})
INACTIVE_ACCT_STATUSES = frozenset({"inactive", "blocked"})

BASE_TX_COLUMNS = [
    "transaction_id",
    "account_id",
    "transaction_date",
    "transaction_time",
    "transaction_type",
    "transaction_amount",
    "transaction_mode",
    "merchant_name",
    "transaction_location",
    "transaction_status",
]


@dataclass
class Mission02Result:
    """Outputs and reconciliation metrics for Mission 02."""

    cleaned_transactions: pd.DataFrame
    quarantined_transactions: pd.DataFrame
    invalid_transactions: pd.DataFrame
    inactive_blocked_transactions: pd.DataFrame
    output_paths: dict[str, Path]
    summary_rows: list[dict[str, Any]]
    reconciliation_passed: bool


def _compute_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _parse_iso_date(series: pd.Series) -> pd.Series:
    parsed = pd.to_datetime(series, errors="coerce")
    return parsed.dt.strftime("%Y-%m-%d")


def _parse_time_hms(series: pd.Series) -> pd.Series:
    parsed = pd.to_datetime(series.astype(str), format="mixed", errors="coerce")
    return parsed.dt.strftime("%H:%M:%S")


def _classify_negative_amount(tx_type: str, amount: float) -> str:
    if amount == 0:
        return "ZERO_AMOUNT_INVALID"
    if tx_type == "credit":
        return "NEGATIVE_CREDIT_POSSIBLE_REVERSAL_REVIEW"
    if tx_type == "debit":
        return "NEGATIVE_DEBIT_POSSIBLE_REFUND_REVIEW"
    return "NEGATIVE_AMOUNT_REVIEW"


def _resolve_existing(primary: Path, *fallbacks: Path) -> Path:
    for candidate in (primary, *fallbacks):
        if candidate.is_file():
            return candidate
    return primary


def run_mission_02(
    raw_transactions_path: Path = PROJECT_ROOT / "Data" / "Raw" / "transactions.csv",
    clean_accounts_path: Path = PROJECT_ROOT / "final_handover" / "clean_accounts.csv",
    invalid_accounts_path: Path = PROJECT_ROOT / "final_handover" / "invalid_accounts.csv",
    raw_accounts_path: Path = PROJECT_ROOT / "Data" / "Raw" / "accounts.csv",
    output_dir: Path = PROJECT_ROOT / "reports" / "mission_02",
) -> Mission02Result:
    """Execute restartable Transaction ETL with full audit & reconciliation."""
    output_dir.mkdir(parents=True, exist_ok=True)
    clean_accounts_path = _resolve_existing(
        clean_accounts_path,
        PROJECT_ROOT / "reports" / "mission_01" / "clean_accounts.csv",
        PROJECT_ROOT / "output" / "final_handover" / "clean_accounts.csv",
    )
    invalid_accounts_path = _resolve_existing(
        invalid_accounts_path,
        PROJECT_ROOT / "reports" / "mission_01" / "invalid_master_records.csv",
        PROJECT_ROOT / "output" / "final_handover" / "invalid_accounts.csv",
    )
    if not raw_transactions_path.is_file():
        raise FileNotFoundError(f"Missing transactions CSV: {raw_transactions_path}")

    raw_df = pd.read_csv(raw_transactions_path, dtype=str, keep_default_na=False)
    raw_df.columns = [c.strip() for c in raw_df.columns]
    raw_count = len(raw_df)

    # Stage 1: Exact byte/string row deduplication (keeps first occurrence)
    exact_dup_mask = raw_df.duplicated(keep="first")
    exact_dups_df = raw_df[exact_dup_mask].copy()
    exact_dups_df["rejection_reason"] = "Exact duplicate transaction row"
    dedup_df = raw_df[~exact_dup_mask].copy().reset_index(drop=True)

    # Standardize text fields cleanly
    for col in [
        "transaction_id",
        "account_id",
        "transaction_type",
        "transaction_mode",
        "merchant_name",
        "transaction_location",
        "transaction_status",
    ]:
        dedup_df[col] = dedup_df[col].astype(str).str.strip()

    dedup_df["transaction_type"] = dedup_df["transaction_type"].str.lower()
    dedup_df["transaction_mode"] = dedup_df["transaction_mode"].str.lower()
    dedup_df["transaction_status"] = dedup_df["transaction_status"].str.lower()

    parsed_date = _parse_iso_date(dedup_df["transaction_date"])
    parsed_time = _parse_time_hms(dedup_df["transaction_time"])
    numeric_amt = pd.to_numeric(dedup_df["transaction_amount"], errors="coerce")

    dedup_df["transaction_date"] = parsed_date.fillna("")
    dedup_df["transaction_time"] = parsed_time.fillna("")
    dedup_df["numeric_amount"] = numeric_amt

    # Lookup account status from clean_accounts + raw_accounts (so inactive/blocked & rejected accounts are visible)
    clean_acc_df = pd.read_csv(clean_accounts_path, dtype=str, keep_default_na=False)
    raw_acc_df = pd.read_csv(raw_accounts_path, dtype=str, keep_default_na=False)
    invalid_acc_df = (
        pd.read_csv(invalid_accounts_path, dtype=str, keep_default_na=False)
        if invalid_accounts_path.is_file()
        else pd.DataFrame(columns=["account_id"])
    )

    acc_status_map = dict(
        zip(
            raw_acc_df["account_id"].str.strip(),
            raw_acc_df["account_status"].str.strip().str.lower(),
        )
    )
    valid_clean_account_ids = set(clean_acc_df["account_id"].str.strip())
    if "account_id" in invalid_acc_df.columns:
        rejected_account_ids = set(invalid_acc_df["account_id"].str.strip()) - {""}
    elif "record_key" in invalid_acc_df.columns:
        if "dataset_name" in invalid_acc_df.columns:
            acct_mask = invalid_acc_df["dataset_name"].str.strip().str.lower() == "account master"
            rejected_account_ids = set(invalid_acc_df.loc[acct_mask, "record_key"].str.strip()) - {""}
        else:
            rejected_account_ids = set(invalid_acc_df["record_key"].str.strip()) - {""}
    else:
        rejected_account_ids = set()

    dedup_df["account_status"] = dedup_df["account_id"].map(acc_status_map).fillna("")

    # Stage 2: Incomplete vs Invalid/Review vs Clean
    incomplete_mask = (
        (dedup_df["transaction_id"] == "")
        | (dedup_df["account_id"] == "")
        | (dedup_df["transaction_date"] == "")
        | (dedup_df["transaction_time"] == "")
        | dedup_df["numeric_amount"].isna()
        | (dedup_df["transaction_type"] == "")
        | (dedup_df["transaction_mode"] == "")
        | (dedup_df["transaction_status"] == "")
    )

    invalid_reasons: list[str] = []
    amount_classifications: list[str] = []
    is_invalid_or_review: list[bool] = []
    is_inactive_blocked: list[bool] = []

    for idx, row in dedup_df.iterrows():
        if incomplete_mask.iloc[idx]:
            reasons = []
            if row["transaction_id"] == "":
                reasons.append("Missing transaction_id")
            if row["account_id"] == "":
                reasons.append("Missing account_id")
            if row["transaction_date"] == "":
                reasons.append("Invalid or missing transaction_date")
            if row["transaction_time"] == "":
                reasons.append("Invalid or missing transaction_time")
            if pd.isna(row["numeric_amount"]):
                reasons.append("Missing or non-numeric transaction_amount")
            invalid_reasons.append("; ".join(reasons))
            amount_classifications.append("INCOMPLETE_AMOUNT")
            is_invalid_or_review.append(False)
            is_inactive_blocked.append(False)
            continue

        reasons = []
        amt = float(row["numeric_amount"])
        amt_class = "VALID_POSITIVE"
        if amt <= 0:
            amt_class = _classify_negative_amount(row["transaction_type"], amt)
            reasons.append("Zero or negative amount - review")
        if row["transaction_type"] not in VALID_TX_TYPES:
            reasons.append("Invalid transaction type")
        if row["transaction_mode"] not in VALID_TX_MODES:
            reasons.append("Invalid transaction mode")
        if row["transaction_status"] not in VALID_TX_STATUSES:
            reasons.append("Invalid transaction status")

        acct_status = row["account_status"]
        inactive_flag = False
        if acct_status == "":
            reasons.append("Unknown account ID")
        elif acct_status in INACTIVE_ACCT_STATUSES:
            reasons.append("Inactive or blocked account")
            inactive_flag = True

        invalid_reasons.append("; ".join(reasons))
        amount_classifications.append(amt_class)
        is_invalid_or_review.append(len(reasons) > 0)
        is_inactive_blocked.append(inactive_flag and len(reasons) == 1)

    dedup_df["rejection_reason"] = invalid_reasons
    dedup_df["amount_classification"] = amount_classifications
    dedup_df["transaction_amount"] = dedup_df["numeric_amount"].map(
        lambda x: f"{x:.2f}" if pd.notna(x) else ""
    )

    incomplete_df = dedup_df[incomplete_mask].drop(columns=["numeric_amount"]).copy()
    invalid_mask = (~incomplete_mask) & pd.Series(is_invalid_or_review, index=dedup_df.index)
    invalid_df = dedup_df[invalid_mask].drop(columns=["numeric_amount"]).copy()
    inactive_blocked_df = dedup_df[
        (~incomplete_mask) & pd.Series(is_inactive_blocked, index=dedup_df.index)
    ].drop(columns=["numeric_amount"]).copy()

    stage2_clean_df = dedup_df[~incomplete_mask & ~invalid_mask].drop(
        columns=["numeric_amount", "rejection_reason", "amount_classification"]
    ).copy()

    # Stage 3: Conflicting duplicate transaction_id & rejected-account quarantine
    dup_id_mask = stage2_clean_df["transaction_id"].duplicated(keep=False)
    bad_acct_ref_mask = ~stage2_clean_df["account_id"].isin(valid_clean_account_ids)
    quarantine_mask = dup_id_mask | bad_acct_ref_mask

    quarantined_df = stage2_clean_df[quarantine_mask].copy()
    quarantine_reasons = []
    for idx, row in quarantined_df.iterrows():
        q_reasons = []
        if dup_id_mask.loc[idx]:
            q_reasons.append("Duplicate transaction ID - conflicting amounts require investigation")
        if bad_acct_ref_mask.loc[idx]:
            if row["account_id"] in rejected_account_ids:
                q_reasons.append(f"Account {row['account_id']} rejected during master cleaning")
            else:
                q_reasons.append(f"Invalid account reference: {row['account_id']}")
        quarantine_reasons.append("; ".join(q_reasons))
    quarantined_df["rejection_reason"] = quarantine_reasons

    # Deduplicate/order cleanly for deterministic restartable outputs (prevents duplicate loading)
    final_df = stage2_clean_df[~quarantine_mask].copy().sort_values(
        ["transaction_id"]
    ).reset_index(drop=True)

    output_cols = BASE_TX_COLUMNS + ["account_status"]
    final_df = final_df[output_cols]

    # Build combined invalid_transactions export (preserving stage traceability)
    combined_invalid = pd.concat(
        [
            exact_dups_df.assign(etl_stage="STAGE_1_EXACT_DUPLICATE", account_status="", amount_classification="DUPLICATE"),
            incomplete_df.assign(etl_stage="STAGE_2_INCOMPLETE"),
            invalid_df.assign(etl_stage="STAGE_2_INVALID_OR_REVIEW"),
        ],
        ignore_index=True,
        sort=False,
    )

    out_paths = {
        "cleaned_transactions": output_dir / "cleaned_transactions.csv",
        "quarantined_transactions": output_dir / "quarantined_transactions.csv",
        "invalid_transactions": output_dir / "invalid_transactions.csv",
        "inactive_blocked_transactions": output_dir / "inactive_blocked_transactions.csv",
        "transaction_quality_report": output_dir / "transaction_quality_report.csv",
        "etl_processing_summary": output_dir / "etl_processing_summary.csv",
        "etl_checkpoint": output_dir / "etl_run_checkpoint.json",
    }

    # Atomic/overwrite-safe export so reruns never duplicate rows
    final_df.to_csv(out_paths["cleaned_transactions"], index=False, encoding="utf-8")
    quarantined_df.to_csv(out_paths["quarantined_transactions"], index=False, encoding="utf-8")
    combined_invalid.to_csv(out_paths["invalid_transactions"], index=False, encoding="utf-8")
    inactive_blocked_df.to_csv(out_paths["inactive_blocked_transactions"], index=False, encoding="utf-8")

    # Quality report by issue category
    quality_rows = [
        {"metric": "Raw transactions input", "count": raw_count, "stage": "Stage 0"},
        {"metric": "Exact duplicate rows removed", "count": len(exact_dups_df), "stage": "Stage 1"},
        {"metric": "Deduplicated transactions", "count": len(dedup_df), "stage": "Stage 1"},
        {"metric": "Incomplete required fields", "count": len(incomplete_df), "stage": "Stage 2"},
        {"metric": "Inactive or blocked account references", "count": len(inactive_blocked_df), "stage": "Stage 2"},
        {
            "metric": "Negative amounts flagged for reversal/refund review",
            "count": int((invalid_df["amount_classification"].str.startswith("NEGATIVE_")).sum()),
            "stage": "Stage 2",
        },
        {
            "metric": "Zero amount transactions",
            "count": int((invalid_df["amount_classification"] == "ZERO_AMOUNT_INVALID").sum()),
            "stage": "Stage 2",
        },
        {
            "metric": "Invalid domain values / unknown account",
            "count": len(invalid_df) - len(inactive_blocked_df) - int(invalid_df["amount_classification"].isin(["ZERO_AMOUNT_INVALID", "NEGATIVE_CREDIT_POSSIBLE_REVERSAL_REVIEW", "NEGATIVE_DEBIT_POSSIBLE_REFUND_REVIEW", "NEGATIVE_AMOUNT_REVIEW"]).sum()),
            "stage": "Stage 2",
        },
        {"metric": "Clean transactions before Stage 3 quarantine", "count": len(stage2_clean_df), "stage": "Stage 2"},
        {"metric": "Quarantined conflicting duplicate IDs (TXN000009)", "count": int(dup_id_mask.sum()), "stage": "Stage 3"},
        {"metric": "Quarantined rejected-account references (TXN001418)", "count": int(bad_acct_ref_mask.sum()), "stage": "Stage 3"},
        {"metric": "Final accepted transactions (MySQL ready)", "count": len(final_df), "stage": "Stage 3"},
    ]
    pd.DataFrame(quality_rows).to_csv(out_paths["transaction_quality_report"], index=False, encoding="utf-8")

    recon_ok = (
        (raw_count == len(dedup_df) + len(exact_dups_df))
        and (len(dedup_df) == len(stage2_clean_df) + len(incomplete_df) + len(invalid_df))
        and (len(stage2_clean_df) == len(final_df) + len(quarantined_df))
    )
    summary_rows = [
        {
            "raw_transactions": raw_count,
            "exact_duplicates": len(exact_dups_df),
            "after_deduplication": len(dedup_df),
            "incomplete_transactions": len(incomplete_df),
            "stage2_invalid_and_review": len(invalid_df),
            "inactive_blocked_held_for_r06": len(inactive_blocked_df),
            "stage2_clean_transactions": len(stage2_clean_df),
            "quarantined_transactions": len(quarantined_df),
            "final_accepted_transactions": len(final_df),
            "reconciliation_passed": recon_ok,
        }
    ]
    pd.DataFrame(summary_rows).to_csv(out_paths["etl_processing_summary"], index=False, encoding="utf-8")

    checkpoint = {
        "source_file": str(raw_transactions_path),
        "source_sha256": _compute_sha256(raw_transactions_path),
        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
        "final_accepted_count": len(final_df),
        "quarantined_count": len(quarantined_df),
        "reconciliation_passed": recon_ok,
    }
    out_paths["etl_checkpoint"].write_text(json.dumps(checkpoint, indent=2), encoding="utf-8")

    return Mission02Result(
        cleaned_transactions=final_df,
        quarantined_transactions=quarantined_df,
        invalid_transactions=combined_invalid,
        inactive_blocked_transactions=inactive_blocked_df,
        output_paths=out_paths,
        summary_rows=summary_rows,
        reconciliation_passed=recon_ok,
    )


if __name__ == "__main__":
    res = run_mission_02()
    print("Mission 02 Summary:\n", pd.DataFrame(res.summary_rows).to_string(index=False))
