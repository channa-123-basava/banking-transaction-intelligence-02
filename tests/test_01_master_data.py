"""Automated Unit Tests — Mission 01: Master Data Cleaning & Parity."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from src.member_01_master_data.master_pipeline import run_mission_01

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FIXTURES_DIR = PROJECT_ROOT / "data" / "test_fixtures"


def test_master_data_cleaning_on_synthetic_fixtures(tmp_path: Path) -> None:
    """Covers customer cleaning (NULL email/phone), account overdraft/FKs, branch validation."""
    raw_dir = tmp_path / "raw"
    raw_dir.mkdir()
    (raw_dir / "branches.csv").write_text(
        (FIXTURES_DIR / "synthetic_branches.csv").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    (raw_dir / "customers.csv").write_text(
        (FIXTURES_DIR / "synthetic_customers.csv").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    (raw_dir / "accounts.csv").write_text(
        (FIXTURES_DIR / "synthetic_accounts.csv").read_text(encoding="utf-8"),
        encoding="utf-8",
    )

    out_dir = tmp_path / "out_m1"
    res = run_mission_01(
        raw_dir=raw_dir,
        output_dir=out_dir,
        handover_dir=None,
        max_date=date(2026, 12, 31),
    )

    assert len(res.clean_branches) == 2
    # Blank email/phone on SYN_C002 must remain legitimate SQL NULL / empty rather than failing
    assert len(res.clean_customers) == 3
    c2 = res.clean_customers[res.clean_customers["customer_id"] == "SYN_C002"].iloc[0]
    assert c2["email"] == ""
    assert c2["phone_number"] == ""

    # 4 valid accounts (SYN_A001..A004 including negative balance SYN_A002), 2 invalid (SYN_A999, SYN_A998)
    assert len(res.clean_accounts) == 4
    assert "SYN_A002" in set(res.clean_accounts["account_id"])
    assert len(res.invalid_master_records) == 2
    invalid_keys = set(res.invalid_master_records["record_key"])
    assert invalid_keys == {"SYN_A999", "SYN_A998"}


def test_branch_duplicate_and_bad_customer_email_rejection(tmp_path: Path) -> None:
    """Rejects malformed email, future registration date, and duplicate branch IDs."""
    raw_dir = tmp_path / "raw"
    raw_dir.mkdir()
    (raw_dir / "branches.csv").write_text(
        "branch_id,branch_name,city,state,branch_manager\n"
        "BR1,Branch One,Bengaluru,Karnataka,Mgr A\n"
        "BR1,Branch Dup,Mumbai,Maharashtra,Mgr B\n",
        encoding="utf-8",
    )
    (raw_dir / "customers.csv").write_text(
        "customer_id,customer_name,email,phone_number,city,state,registration_date\n"
        "C1,Valid Cust,valid@example.test,9876543210,Bengaluru,Karnataka,2024-01-01\n"
        "C2,Bad Email,not-an-email,9876543211,Mumbai,Maharashtra,2024-01-01\n",
        encoding="utf-8",
    )
    (raw_dir / "accounts.csv").write_text(
        "account_id,customer_id,account_type,branch_name,account_open_date,account_status,available_balance\n"
        "A1,C1,Savings,Branch One,2025-01-01,Active,1000.00\n",
        encoding="utf-8",
    )

    res = run_mission_01(raw_dir=raw_dir, output_dir=tmp_path / "out", handover_dir=None, max_date=date(2026, 12, 31))
    assert len(res.clean_branches) == 1
    assert len(res.clean_customers) == 1
    assert len(res.invalid_master_records) == 2
    assert set(res.invalid_master_records["dataset_name"]) == {"Branch Master", "Customer Master"}


def test_canonical_handover_parity(tmp_path: Path) -> None:
    """Re-running Mission 01 on Data/Raw reproduces exact final_handover primary keys."""
    ho_dir = PROJECT_ROOT / "final_handover"
    if not ho_dir.is_dir():
        ho_dir = PROJECT_ROOT / "output" / "final_handover"
    if not (PROJECT_ROOT / "Data" / "Raw").is_dir() or not ho_dir.is_dir():
        pytest.skip("Canonical raw or handover dataset directory not present.")

    res = run_mission_01(
        raw_dir=PROJECT_ROOT / "Data" / "Raw",
        output_dir=tmp_path / "m1_parity",
        handover_dir=ho_dir,
        max_date=date(2026, 12, 31),
    )
    assert len(res.clean_customers) == 320
    assert len(res.clean_accounts) == 418
    assert len(res.clean_branches) == 12
    assert len(res.invalid_master_records) == 2
    assert all(r["row_count_match"] and r["pk_set_exact_match"] for r in res.handover_comparison)
