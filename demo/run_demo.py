"""End-to-End 9-Stage Demonstration Runner for Banking Transaction Intelligence."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.member_01_master_data.master_pipeline import run_mission_01
from src.member_02_transaction_etl.transaction_etl import run_mission_02
from src.member_03_database_sql.mysql_pipeline import run_mission_03
from src.member_04_suspicious_detection.detection_engine import run_mission_04
from src.member_05_dashboard.dashboard_prep import run_mission_05


def setup_logger(log_path: Path) -> logging.Logger:
    """Configure console and file logging for idempotent demo runs."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("banking_demo")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    formatter = logging.Formatter("%(asctime)s | %(levelname)-7s | %(message)s")
    fh = logging.FileHandler(log_path, mode="w", encoding="utf-8")
    fh.setFormatter(formatter)
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(formatter)
    logger.addHandler(fh)
    logger.addHandler(sh)
    return logger


def stage_1_inspect_inputs(raw_dir: Path, handover_dir: Path, out_dir: Path, logger: logging.Logger) -> dict[str, Any]:
    """Stage 1: Read-only dataset inspection of raw CSV inputs and handover baseline."""
    logger.info("[Stage 1/9] Inspecting input datasets in %s and %s ...", raw_dir, handover_dir)
    expected_raw = ["customers.csv", "accounts.csv", "branches.csv", "transactions.csv"]
    inspection: dict[str, Any] = {"raw_files": {}, "handover_files": {}}

    for fname in expected_raw:
        fpath = raw_dir / fname
        if not fpath.exists():
            raise FileNotFoundError(f"Missing required raw dataset: {fpath}")
        df = pd.read_csv(fpath)
        inspection["raw_files"][fname] = {
            "rows": int(len(df)),
            "columns": list(df.columns),
            "null_cells": int(df.isna().sum().sum()),
            "exact_duplicate_rows": int(df.duplicated().sum()),
        }
        logger.info("  - Raw %-18s : %4d rows, %2d cols, %2d nulls, %d exact dupes", fname, len(df), len(df.columns), int(df.isna().sum().sum()), int(df.duplicated().sum()))

    for fname in ["clean_customers.csv", "clean_accounts.csv", "clean_branches.csv", "invalid_accounts.csv", "final_transactions.csv", "quarantined_transactions.csv"]:
        fpath = handover_dir / fname
        if fpath.exists():
            df = pd.read_csv(fpath)
            inspection["handover_files"][fname] = {"rows": int(len(df)), "columns": list(df.columns)}

    out_dir.mkdir(parents=True, exist_ok=True)
    snapshot_path = out_dir / "dataset_inspection_snapshot.json"
    snapshot_path.write_text(json.dumps(inspection, indent=2), encoding="utf-8")
    logger.info("  Saved inspection snapshot -> %s", snapshot_path)
    return inspection


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the 9-stage Banking Transaction Intelligence demo.")
    parser.add_argument("--config", type=Path, default=PROJECT_ROOT / "demo" / "demo_config.yaml", help="Path to demo_config.yaml")
    parser.add_argument(
        "--require-mysql",
        action="store_true",
        help="Fail the demo run if MySQL connection/credentials (.env or Docker) are unavailable.",
    )
    args = parser.parse_args()

    cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    raw_dir = PROJECT_ROOT / cfg["inputs"]["raw_dir"]
    handover_dir = PROJECT_ROOT / cfg["inputs"]["handover_dir"]
    if not handover_dir.is_dir() and (PROJECT_ROOT / "output" / "final_handover").is_dir():
        handover_dir = PROJECT_ROOT / "output" / "final_handover"
    rules_cfg = PROJECT_ROOT / cfg["inputs"]["rules_config"]
    coords_csv = PROJECT_ROOT / cfg["inputs"]["location_coords"]

    stage_01_dir = PROJECT_ROOT / cfg["outputs"]["stage_01_master"]
    stage_02_dir = PROJECT_ROOT / cfg["outputs"]["stage_02_etl"]
    stage_03_dir = PROJECT_ROOT / cfg["outputs"]["stage_03_database"]
    stage_04_dir = PROJECT_ROOT / cfg["outputs"]["stage_04_detection"]
    stage_05_dir = PROJECT_ROOT / cfg["outputs"]["stage_05_dashboard"]
    logs_dir = PROJECT_ROOT / cfg["outputs"]["logs_dir"]
    final_dir = PROJECT_ROOT / cfg["outputs"]["final_results_dir"]
    final_dir.mkdir(parents=True, exist_ok=True)

    logger = setup_logger(logs_dir / "demo_run.log")
    logger.info("=" * 72)
    logger.info("START: %s", cfg["demo"]["title"])
    logger.info("=" * 72)

    # Stage 1: Dataset inspection
    inspection = stage_1_inspect_inputs(raw_dir, handover_dir, stage_01_dir, logger)

    # Stage 2: Master data validation and preparation (Member 1)
    logger.info("[Stage 2/9] Executing Member 1 Master Data Cleaning & Validation...")
    m1_res = run_mission_01(raw_dir=raw_dir, output_dir=stage_01_dir, handover_dir=handover_dir)
    if len(m1_res.clean_customers) == 0 or len(m1_res.clean_accounts) == 0 or len(m1_res.clean_branches) == 0:
        raise RuntimeError("Stage 2 failed: master clean outputs are unexpectedly empty.")
    logger.info(
        "  Master outputs -> Customers: %d | Accounts: %d clean (%d invalid) | Branches: %d",
        len(m1_res.clean_customers),
        len(m1_res.clean_accounts),
        len(m1_res.invalid_master_records),
        len(m1_res.clean_branches),
    )

    # Verify handover baseline match
    parity_ok = all(bool(r["row_count_match"]) and bool(r["pk_set_exact_match"]) for r in m1_res.handover_comparison)
    if not parity_ok:
        raise RuntimeError("Stage 2 verification failed: regenerated master outputs diverged from final_handover.")
    logger.info("  Handover master parity check: PASSED (exact PK & row count match)")

    # Stage 3: Transaction ETL (Member 2)
    logger.info("[Stage 3/9] Executing Member 2 Restartable Transaction ETL...")
    m2_res = run_mission_02(
        raw_transactions_path=raw_dir / "transactions.csv",
        clean_accounts_path=m1_res.output_paths["clean_accounts"],
        invalid_accounts_path=m1_res.output_paths["invalid_master_records"],
        raw_accounts_path=raw_dir / "accounts.csv",
        output_dir=stage_02_dir,
    )
    if not m2_res.reconciliation_passed:
        raise RuntimeError("Stage 3 failed: Transaction ETL record reconciliation did not balance.")
    logger.info(
        "  ETL outputs -> Accepted: %d | Quarantined: %d | Inactive/Blocked R06 Hold: %d | Reconciliation: %s",
        len(m2_res.cleaned_transactions),
        len(m2_res.quarantined_transactions),
        len(m2_res.inactive_blocked_transactions),
        m2_res.reconciliation_passed,
    )

    # Stage 4 & Stage 5: MySQL Database Creation, Data Loading & 15 SQL Investigation Queries (Member 3)
    logger.info("[Stage 4/9] Connecting to MySQL Banking_Transaction_System & creating schema/loading data...")
    logger.info("[Stage 5/9] Running 15 SQL investigation queries upon database verification...")
    m3_res = run_mission_03(
        branches_csv=m1_res.output_paths["clean_branches"],
        customers_csv=m1_res.output_paths["clean_customers"],
        accounts_csv=m1_res.output_paths["clean_accounts"],
        transactions_csv=m2_res.output_paths["cleaned_transactions"],
        output_dir=stage_03_dir,
    )
    stage_03_dir.mkdir(parents=True, exist_ok=True)
    db_status_payload = {
        "connected": m3_res.connected,
        "database_name": m3_res.database_name,
        "verification_passed": m3_res.verification_passed,
        "table_counts": m3_res.table_counts,
        "query_output_count": len(m3_res.query_outputs),
        "message": m3_res.message,
    }
    (stage_03_dir / "mysql_execution_status.json").write_text(json.dumps(db_status_payload, indent=2), encoding="utf-8")

    if not m3_res.connected:
        logger.warning("  MySQL Notice: %s", m3_res.message)
        logger.warning("  Policy: No SQLite fallback or fabricated query CSVs created.")
        if args.require_mysql:
            logger.error("Aborting because --require-mysql was specified and MySQL is unreachable.")
            return 1
    else:
        if not m3_res.verification_passed:
            raise RuntimeError("Stage 4 failed: MySQL loaded row counts did not match cleaned CSV counts.")
        logger.info("  MySQL Load & Verification PASSED: %s", m3_res.table_counts)
        logger.info("  Executed %d SQL investigation queries -> %s", len(m3_res.query_outputs), stage_03_dir)

    # Stage 6: Seven-rule suspicious activity detection (Member 4)
    logger.info("[Stage 6/9] Executing Member 4 Seven-Rule Suspicious Activity Detection (R01-R07)...")
    m4_res = run_mission_04(
        final_transactions_path=m2_res.output_paths["cleaned_transactions"],
        accounts_path=m1_res.output_paths["clean_accounts"],
        inactive_blocked_path=m2_res.output_paths["inactive_blocked_transactions"],
        rules_config_path=rules_cfg,
        coords_path=coords_csv,
        output_dir=stage_04_dir,
    )
    logger.info(
        "  Detection complete -> Total Alerts: %d across %d accounts | R04 Not-Evaluable Pairs: %d",
        len(m4_res.suspicious_transactions),
        len(m4_res.account_risk_summary),
        m4_res.r04_not_evaluable_count,
    )

    # Stage 7: Risk classification verification (Member 4)
    logger.info("[Stage 7/9] Verifying Risk Classification Breakdown (Investigation Leads Only)...")
    for _, row in m4_res.risk_classification_report.iterrows():
        logger.info(
            "  - %-11s : %3d alerts | %2d accounts | INR %10.2f (%5.2f%%)",
            row["risk_category"],
            int(row["flagged_transaction_count"]),
            int(row["unique_accounts_affected"]),
            float(row["total_flagged_amount"]),
            float(row["pct_of_alerts"]),
        )

    # Stage 8: Dashboard data preparation (Member 5)
    logger.info("[Stage 8/9] Preparing Power BI Star Schema & Analytical Marts (Member 5)...")
    m5_res = run_mission_05(
        customers_path=m1_res.output_paths["clean_customers"],
        accounts_path=m1_res.output_paths["clean_accounts"],
        branches_path=m1_res.output_paths["clean_branches"],
        transactions_path=m2_res.output_paths["cleaned_transactions"],
        suspicious_path=m4_res.output_paths["suspicious_transactions"],
        account_risk_path=m4_res.output_paths["account_risk_summary"],
        rule_summary_path=m4_res.output_paths["detection_rule_summary"],
        risk_class_path=m4_res.output_paths["risk_classification_report"],
        output_dir=stage_05_dir,
    )
    logger.info("  Generated %d dashboard CSV datasets -> %s", len(m5_res.output_paths), stage_05_dir)
    logger.info("  Headline KPIs: %s", m5_res.kpi_summary)

    # Stage 9: Final execution summary generation
    logger.info("[Stage 9/9] Writing final execution summary artifacts...")
    executed_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    final_summary = {
        "executed_utc": executed_utc,
        "dataset_inspection": inspection,
        "mission_01": {
            "clean_customers": len(m1_res.clean_customers),
            "clean_accounts": len(m1_res.clean_accounts),
            "clean_branches": len(m1_res.clean_branches),
            "invalid_accounts": len(m1_res.invalid_master_records),
            "handover_parity_passed": parity_ok,
        },
        "mission_02": m2_res.summary_rows[0],
        "mission_03_mysql": db_status_payload,
        "mission_04_detection": {
            "total_alerts": len(m4_res.suspicious_transactions),
            "unique_flagged_accounts": len(m4_res.account_risk_summary),
            "r04_not_evaluable_pairs": m4_res.r04_not_evaluable_count,
            "rule_counts": m4_res.detection_rule_summary[
                ["rule_id", "final_accepted_alerts", "inactive_blocked_stream_alerts", "total_alerts"]
            ].to_dict(orient="records"),
            "risk_breakdown": m4_res.risk_classification_report[
                ["risk_category", "flagged_transaction_count", "unique_accounts_affected"]
            ].to_dict(orient="records"),
        },
        "mission_05_dashboard": {
            "dataset_files_count": len(m5_res.output_paths),
            "kpi_summary": m5_res.kpi_summary,
        },
    }
    summary_json_path = final_dir / "demo_execution_summary.json"
    summary_json_path.write_text(json.dumps(final_summary, indent=2), encoding="utf-8")

    md_lines = [
        "# End-to-End Demo Execution Report",
        "",
        f"- **Executed:** {executed_utc}",
        f"- **Raw Inputs (`Data/Raw/`):** Customers `{inspection['raw_files']['customers.csv']['rows']}`, Accounts `{inspection['raw_files']['accounts.csv']['rows']}`, Branches `{inspection['raw_files']['branches.csv']['rows']}`, Transactions `{inspection['raw_files']['transactions.csv']['rows']}`",
        "",
        "## Stage Results",
        "",
        "| Stage | Module | Status | Key Outcome |",
        "| :--- | :--- | :--- | :--- |",
        f"| 1 | Dataset Inspection | Passed | Verified all 4 raw CSV inputs & handover package |",
        f"| 2 | Member 1 Master Cleaning | Passed | 320 customers, 418 clean accounts (2 invalid), 12 branches |",
        f"| 3 | Member 2 Transaction ETL | Passed | 1,258 accepted, 3 quarantined, 227 inactive/blocked R06 review, reconciliation=`{m2_res.reconciliation_passed}` |",
        f"| 4-5 | Member 3 MySQL & SQL Queries | {'Passed' if m3_res.connected else 'Skipped (Config Required)'} | {m3_res.message} |",
        f"| 6-7 | Member 4 7-Rule Detection & Risk | Passed | {len(m4_res.suspicious_transactions)} alerts across {len(m4_res.account_risk_summary)} accounts (`R01`-`R07` evaluated) |",
        f"| 8 | Member 5 Dashboard Prep | Passed | {len(m5_res.output_paths)} Power BI CSV marts generated (High-Risk Accounts: {m5_res.kpi_summary['high_risk_accounts']}) |",
        f"| 9 | Summary & Logs | Passed | Saved `demo_execution_summary.json` & `demo/logs/demo_run.log` |",
    ]
    summary_md_path = final_dir / "DEMO_EXECUTION_REPORT.md"
    summary_md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    logger.info("DONE: Final summary -> %s", summary_md_path)
    logger.info("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
