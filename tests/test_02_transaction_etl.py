"""Automated Unit Tests — Mission 02: Transaction ETL, Edge Cases & Reconciliation."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from src.member_01_master_data.master_pipeline import run_mission_01
from src.member_02_transaction_etl.transaction_etl import run_mission_02

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FIXTURES_DIR = PROJECT_ROOT / "data" / "test_fixtures"


def test_transaction_etl_edge_cases_on_synthetic_fixtures(tmp_path: Path) -> None:
    """Covers exact dedupe, conflicting duplicate TXN quarantine, FK failure, negative reversal investigation, bad time, inactive hold."""
    raw_dir = tmp_path / "raw"
    raw_dir.mkdir()
    for src_name, dst_name in [
        ("synthetic_branches.csv", "branches.csv"),
        ("synthetic_customers.csv", "customers.csv"),
        ("synthetic_accounts.csv", "accounts.csv"),
        ("synthetic_transactions.csv", "transactions.csv"),
    ]:
        (raw_dir / dst_name).write_text((FIXTURES_DIR / src_name).read_text(encoding="utf-8"), encoding="utf-8")

    m1_res = run_mission_01(raw_dir=raw_dir, output_dir=tmp_path / "m1", handover_dir=None, max_date=date(2026, 12, 31))
    m2_res = run_mission_02(
        raw_transactions_path=raw_dir / "transactions.csv",
        clean_accounts_path=m1_res.output_paths["clean_accounts"],
        invalid_accounts_path=m1_res.output_paths["invalid_master_records"],
        raw_accounts_path=raw_dir / "accounts.csv",
        output_dir=tmp_path / "m2",
    )

    assert m2_res.reconciliation_passed is True
    # SYN_T013 exact duplicate (1 row removed): 16 raw -> 15 deduplicated
    summary = m2_res.summary_rows[0]
    assert summary["raw_transactions"] == 16
    assert summary["exact_duplicates"] == 1
    assert summary["after_deduplication"] == 15

    # SYN_T014 has bad time 99:99:99 -> invalid/incomplete (1 incomplete)
    assert summary["incomplete_transactions"] == 1

    # SYN_T009 (Inactive) + SYN_T010 (Blocked) held cleanly for R06
    assert set(m2_res.inactive_blocked_transactions["transaction_id"]) == {"SYN_T009", "SYN_T010"}

    # SYN_T013 appears in invalid/review log twice: 1 exact DUPLICATE row + 1 NEGATIVE_CREDIT_POSSIBLE_REVERSAL_REVIEW row
    inv_df = m2_res.invalid_transactions
    neg_rows = inv_df[inv_df["transaction_id"] == "SYN_T013"]
    assert set(neg_rows["amount_classification"]) == {
        "DUPLICATE",
        "NEGATIVE_CREDIT_POSSIBLE_REVERSAL_REVIEW",
    }

    # Quarantined: 2x SYN_T012 conflicting amounts + 1x SYN_T011 referencing rejected SYN_A999
    assert len(m2_res.quarantined_transactions) == 3
    assert set(m2_res.quarantined_transactions["transaction_id"]) == {"SYN_T011", "SYN_T012"}

    # Accepted rows preserve failed (SYN_T005, SYN_T006) & pending (SYN_T008) statuses
    accepted_statuses = set(m2_res.cleaned_transactions["transaction_status"])
    assert {"success", "failed", "pending"}.issubset(accepted_statuses)
    assert "SYN_T012" not in set(m2_res.cleaned_transactions["transaction_id"])
    assert "SYN_T011" not in set(m2_res.cleaned_transactions["transaction_id"])


def test_canonical_etl_matches_handover_counts(tmp_path: Path) -> None:
    """Verifies exact reconciliation (1503 -> 1258) and exact TXN match vs final_handover."""
    if not (PROJECT_ROOT / "Data" / "Raw" / "transactions.csv").is_file():
        pytest.skip("Canonical raw transactions CSV not present.")

    ho_dir = PROJECT_ROOT / "final_handover"
    if not ho_dir.is_dir():
        ho_dir = PROJECT_ROOT / "output" / "final_handover"

    res = run_mission_02(
        raw_transactions_path=PROJECT_ROOT / "Data" / "Raw" / "transactions.csv",
        clean_accounts_path=ho_dir / "clean_accounts.csv",
        invalid_accounts_path=ho_dir / "invalid_accounts.csv",
        raw_accounts_path=PROJECT_ROOT / "Data" / "Raw" / "accounts.csv",
        output_dir=tmp_path / "m2_real",
    )
    assert res.reconciliation_passed is True
    assert len(res.cleaned_transactions) == 1258
    assert len(res.quarantined_transactions) == 3
    assert len(res.inactive_blocked_transactions) == 227

    handover_tx = pd.read_csv(ho_dir / "final_transactions.csv", dtype=str)
    assert set(res.cleaned_transactions["transaction_id"]) == set(handover_tx["transaction_id"])
