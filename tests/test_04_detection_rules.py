"""Automated Unit Tests — Mission 04: All 7 Suspicious Detection Rules & Risk Classification."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.member_04_suspicious_detection.detection_engine import (
    DetectionConfig,
    detect_suspicious_transactions,
    load_location_coordinates,
    run_mission_04,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _base_accounts() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"account_id": "A_ACT", "customer_id": "C1", "account_status": "active"},
            {"account_id": "A_INACT", "customer_id": "C2", "account_status": "inactive"},
        ]
    )


def test_r01_high_value_and_risk_category() -> None:
    cfg = DetectionConfig.from_yaml(PROJECT_ROOT / "config" / "detection_rules.yaml")
    tx = pd.DataFrame(
        [
            {
                "transaction_id": "T1",
                "account_id": "A_ACT",
                "transaction_date": "2026-10-01",
                "transaction_time": "10:00:00",
                "transaction_type": "debit",
                "transaction_amount": 75000.0,
                "transaction_mode": "neft",
                "transaction_status": "success",
                "transaction_location": "Bengaluru",
            }
        ]
    )
    alerts, _ = detect_suspicious_transactions(tx, _base_accounts(), cfg, {}, source_stream="SYNTHETIC")
    assert len(alerts) == 1
    assert "R01" in alerts.iloc[0]["detection_rule_id"]
    assert alerts.iloc[0]["risk_category"] in {"Low Risk", "Medium Risk", "High Risk"}


def test_r02_rapid_transactions() -> None:
    cfg = DetectionConfig.from_yaml(PROJECT_ROOT / "config" / "detection_rules.yaml")
    tx = pd.DataFrame(
        [
            {"transaction_id": "T1", "account_id": "A_ACT", "transaction_date": "2026-10-01", "transaction_time": "10:00:00", "transaction_type": "debit", "transaction_amount": 200.0, "transaction_mode": "upi", "transaction_status": "success", "transaction_location": "Bengaluru"},
            {"transaction_id": "T2", "account_id": "A_ACT", "transaction_date": "2026-10-01", "transaction_time": "10:04:00", "transaction_type": "debit", "transaction_amount": 250.0, "transaction_mode": "upi", "transaction_status": "success", "transaction_location": "Bengaluru"},
        ]
    )
    alerts, _ = detect_suspicious_transactions(tx, _base_accounts(), cfg, {}, source_stream="SYNTHETIC")
    assert len(alerts) == 2
    assert all("R02" in r for r in alerts["detection_rule_id"])


def test_r03_high_daily_frequency() -> None:
    cfg = DetectionConfig.from_yaml(PROJECT_ROOT / "config" / "detection_rules.yaml")
    tx = pd.DataFrame(
        [
            {
                "transaction_id": f"TD{i:02d}",
                "account_id": "A_ACT",
                "transaction_date": "2026-10-02",
                "transaction_time": f"12:{i:02d}:00",
                "transaction_type": "debit",
                "transaction_amount": 100.0,
                "transaction_mode": "upi",
                "transaction_status": "success",
                "transaction_location": "Bengaluru",
            }
            for i in range(11)
        ]
    )
    # Use larger gap to isolate frequency -> spread across hours (1..11 hours -> 01:00..11:00) so R02 stays silent
    tx["transaction_time"] = [f"{i+1:02d}:00:00" for i in range(11)]
    alerts, _ = detect_suspicious_transactions(tx, _base_accounts(), cfg, {}, source_stream="SYNTHETIC")
    assert len(alerts) == 11
    assert all("R03" in r for r in alerts["detection_rule_id"])


def test_r04_geographical_anomaly_and_not_evaluable_missing_coords() -> None:
    cfg = DetectionConfig.from_yaml(PROJECT_ROOT / "config" / "detection_rules.yaml")
    coords = load_location_coordinates(PROJECT_ROOT / "config" / "location_coordinates.csv")

    # 1. Impossible travel Bengaluru -> Mumbai in 20 minutes
    tx_geo = pd.DataFrame(
        [
            {"transaction_id": "G1", "account_id": "A_ACT", "transaction_date": "2026-10-03", "transaction_time": "09:00:00", "transaction_type": "debit", "transaction_amount": 300.0, "transaction_mode": "card", "transaction_status": "success", "transaction_location": "Bengaluru"},
            {"transaction_id": "G2", "account_id": "A_ACT", "transaction_date": "2026-10-03", "transaction_time": "09:20:00", "transaction_type": "debit", "transaction_amount": 300.0, "transaction_mode": "card", "transaction_status": "success", "transaction_location": "Mumbai"},
        ]
    )
    alerts_geo, not_eval = detect_suspicious_transactions(tx_geo, _base_accounts(), cfg, coords, source_stream="SYNTHETIC")
    assert not_eval == 0
    assert any("R04" in r for r in alerts_geo["detection_rule_id"])

    # 2. Unknown city -> explicitly counted as Not Evaluable instead of fabricating distance
    tx_unk = pd.DataFrame(
        [
            {"transaction_id": "U1", "account_id": "A_ACT", "transaction_date": "2026-10-03", "transaction_time": "14:00:00", "transaction_type": "debit", "transaction_amount": 300.0, "transaction_mode": "card", "transaction_status": "success", "transaction_location": "Bengaluru"},
            {"transaction_id": "U2", "account_id": "A_ACT", "transaction_date": "2026-10-03", "transaction_time": "14:30:00", "transaction_type": "debit", "transaction_amount": 300.0, "transaction_mode": "card", "transaction_status": "success", "transaction_location": "AtlantisUnknownCity"},
        ]
    )
    alerts_unk, not_eval_unk = detect_suspicious_transactions(tx_unk, _base_accounts(), cfg, coords, source_stream="SYNTHETIC")
    assert not_eval_unk == 1
    assert alerts_unk.empty or not any("R04" in r for r in alerts_unk["detection_rule_id"])


def test_r05_failed_then_success_and_r06_inactive_and_r07_debit_spike() -> None:
    cfg = DetectionConfig.from_yaml(PROJECT_ROOT / "config" / "detection_rules.yaml")

    # R05: 2 failed followed by 1 success
    tx_r05 = pd.DataFrame(
        [
            {"transaction_id": "F1", "account_id": "A_ACT", "transaction_date": "2026-10-04", "transaction_time": "08:00:00", "transaction_type": "debit", "transaction_amount": 500.0, "transaction_mode": "upi", "transaction_status": "failed", "transaction_location": "Bengaluru"},
            {"transaction_id": "F2", "account_id": "A_ACT", "transaction_date": "2026-10-04", "transaction_time": "08:30:00", "transaction_type": "debit", "transaction_amount": 500.0, "transaction_mode": "upi", "transaction_status": "failed", "transaction_location": "Bengaluru"},
            {"transaction_id": "S1", "account_id": "A_ACT", "transaction_date": "2026-10-04", "transaction_time": "09:00:00", "transaction_type": "debit", "transaction_amount": 500.0, "transaction_mode": "upi", "transaction_status": "success", "transaction_location": "Bengaluru"},
        ]
    )
    a_r05, _ = detect_suspicious_transactions(tx_r05, _base_accounts(), cfg, {}, source_stream="SYNTHETIC")
    assert set(a_r05["transaction_id"]) == {"S1"}
    assert "R05" in a_r05.iloc[0]["detection_rule_id"]

    # R06: Inactive account attempt
    tx_r06 = pd.DataFrame(
        [
            {"transaction_id": "IA1", "account_id": "A_INACT", "transaction_date": "2026-10-05", "transaction_time": "10:00:00", "transaction_type": "debit", "transaction_amount": 900.0, "transaction_mode": "atm", "transaction_status": "success", "transaction_location": "Bengaluru"}
        ]
    )
    a_r06, _ = detect_suspicious_transactions(tx_r06, _base_accounts(), cfg, {}, source_stream="SYNTHETIC")
    assert len(a_r06) == 1
    assert "R06" in a_r06.iloc[0]["detection_rule_id"]

    # R07: Unusual debit spike (> 3x historical mean & >= 10,000)
    tx_r07 = pd.DataFrame(
        [
            {"transaction_id": "D1", "account_id": "A_ACT", "transaction_date": "2026-10-06", "transaction_time": "08:00:00", "transaction_type": "debit", "transaction_amount": 500.0, "transaction_mode": "upi", "transaction_status": "success", "transaction_location": "Bengaluru"},
            {"transaction_id": "D2", "account_id": "A_ACT", "transaction_date": "2026-10-07", "transaction_time": "08:00:00", "transaction_type": "debit", "transaction_amount": 600.0, "transaction_mode": "upi", "transaction_status": "success", "transaction_location": "Bengaluru"},
            {"transaction_id": "D3", "account_id": "A_ACT", "transaction_date": "2026-10-08", "transaction_time": "08:00:00", "transaction_type": "debit", "transaction_amount": 700.0, "transaction_mode": "upi", "transaction_status": "success", "transaction_location": "Bengaluru"},
            {"transaction_id": "D4_SPIKE", "account_id": "A_ACT", "transaction_date": "2026-10-09", "transaction_time": "08:00:00", "transaction_type": "debit", "transaction_amount": 25000.0, "transaction_mode": "neft", "transaction_status": "success", "transaction_location": "Bengaluru"},
        ]
    )
    a_r07, _ = detect_suspicious_transactions(tx_r07, _base_accounts(), cfg, {}, source_stream="SYNTHETIC")
    assert set(a_r07["transaction_id"]) == {"D4_SPIKE"}
    assert "R07" in a_r07.iloc[0]["detection_rule_id"]


def test_canonical_detection_all_seven_rules_and_disclaimer(tmp_path: Path) -> None:
    """Confirms all 7 rules execute against real data streams with investigation disclaimer."""
    if not (PROJECT_ROOT / "reports" / "mission_02" / "cleaned_transactions.csv").is_file():
        pytest.skip("Mission 02 canonical outputs not present.")

    res = run_mission_04(
        final_transactions_path=PROJECT_ROOT / "reports" / "mission_02" / "cleaned_transactions.csv",
        accounts_path=PROJECT_ROOT / "reports" / "mission_01" / "clean_accounts.csv",
        inactive_blocked_path=PROJECT_ROOT / "reports" / "mission_02" / "inactive_blocked_transactions.csv",
        output_dir=tmp_path / "m4_real",
    )
    assert len(res.detection_rule_summary) == 7
    assert (res.detection_rule_summary["total_alerts"] > 0).all()
    assert res.r04_not_evaluable_count == 0
    assert all(
        "NOT proof of fraud" in note
        for note in res.risk_classification_report["action_note"]
    )
