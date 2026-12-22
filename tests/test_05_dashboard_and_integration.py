"""Automated Integration Tests — Mission 05 Dashboard Prep, Full Pipeline & Rerun Idempotency."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from src.member_01_master_data.master_pipeline import run_mission_01
from src.member_02_transaction_etl.transaction_etl import run_mission_02
from src.member_04_suspicious_detection.detection_engine import run_mission_04
from src.member_05_dashboard.dashboard_prep import run_mission_05

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FIXTURES_DIR = PROJECT_ROOT / "data" / "test_fixtures"


def test_end_to_end_pipeline_and_rerun_recovery(tmp_path: Path) -> None:
    """Runs Missions 01 -> 02 -> 04 -> 05 twice on synthetic fixtures verifying exact rerun idempotency."""
    raw_dir = tmp_path / "raw"
    raw_dir.mkdir()
    for src_name, dst_name in [
        ("synthetic_branches.csv", "branches.csv"),
        ("synthetic_customers.csv", "customers.csv"),
        ("synthetic_accounts.csv", "accounts.csv"),
        ("synthetic_transactions.csv", "transactions.csv"),
    ]:
        (raw_dir / dst_name).write_text((FIXTURES_DIR / src_name).read_text(encoding="utf-8"), encoding="utf-8")

    # Run 1
    m1_a = run_mission_01(raw_dir=raw_dir, output_dir=tmp_path / "run_out" / "m1", handover_dir=None, max_date=date(2026, 12, 31))
    m2_a = run_mission_02(
        raw_transactions_path=raw_dir / "transactions.csv",
        clean_accounts_path=m1_a.output_paths["clean_accounts"],
        invalid_accounts_path=m1_a.output_paths["invalid_master_records"],
        raw_accounts_path=raw_dir / "accounts.csv",
        output_dir=tmp_path / "run_out" / "m2",
    )
    m4_a = run_mission_04(
        final_transactions_path=m2_a.output_paths["cleaned_transactions"],
        accounts_path=m1_a.output_paths["clean_accounts"],
        inactive_blocked_path=m2_a.output_paths["inactive_blocked_transactions"],
        output_dir=tmp_path / "run_out" / "m4",
    )
    m5_a = run_mission_05(
        customers_path=m1_a.output_paths["clean_customers"],
        accounts_path=m1_a.output_paths["clean_accounts"],
        branches_path=m1_a.output_paths["clean_branches"],
        transactions_path=m2_a.output_paths["cleaned_transactions"],
        suspicious_path=m4_a.output_paths["suspicious_transactions"],
        account_risk_path=m4_a.output_paths["account_risk_summary"],
        rule_summary_path=m4_a.output_paths["detection_rule_summary"],
        risk_class_path=m4_a.output_paths["risk_classification_report"],
        output_dir=tmp_path / "run_out" / "m5",
    )

    assert len(m5_a.output_paths) == 14
    assert m5_a.kpi_summary["total_transaction_count"] == len(m2_a.cleaned_transactions)
    assert m5_a.kpi_summary["suspicious_transactions"] == len(m4_a.suspicious_transactions)

    # Run 2 (rerun into identical output directory to test restart/recovery idempotency)
    m1_b = run_mission_01(raw_dir=raw_dir, output_dir=tmp_path / "run_out" / "m1", handover_dir=None, max_date=date(2026, 12, 31))
    m2_b = run_mission_02(
        raw_transactions_path=raw_dir / "transactions.csv",
        clean_accounts_path=m1_b.output_paths["clean_accounts"],
        invalid_accounts_path=m1_b.output_paths["invalid_master_records"],
        raw_accounts_path=raw_dir / "accounts.csv",
        output_dir=tmp_path / "run_out" / "m2",
    )
    m4_b = run_mission_04(
        final_transactions_path=m2_b.output_paths["cleaned_transactions"],
        accounts_path=m1_b.output_paths["clean_accounts"],
        inactive_blocked_path=m2_b.output_paths["inactive_blocked_transactions"],
        output_dir=tmp_path / "run_out" / "m4",
    )
    m5_b = run_mission_05(
        customers_path=m1_b.output_paths["clean_customers"],
        accounts_path=m1_b.output_paths["clean_accounts"],
        branches_path=m1_b.output_paths["clean_branches"],
        transactions_path=m2_b.output_paths["cleaned_transactions"],
        suspicious_path=m4_b.output_paths["suspicious_transactions"],
        account_risk_path=m4_b.output_paths["account_risk_summary"],
        rule_summary_path=m4_b.output_paths["detection_rule_summary"],
        risk_class_path=m4_b.output_paths["risk_classification_report"],
        output_dir=tmp_path / "run_out" / "m5",
    )

    assert len(m2_a.cleaned_transactions) == len(m2_b.cleaned_transactions)
    assert len(m4_a.suspicious_transactions) == len(m4_b.suspicious_transactions)
    assert m5_a.kpi_summary == m5_b.kpi_summary
