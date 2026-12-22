"""Mission 05 – Power BI Refresh-Ready Dataset & KPI Generator.

Consumes actual cleaned master tables (`clean_customers.csv`, `clean_accounts.csv`,
`clean_branches.csv`), accepted transactions (`final_transactions.csv`), and
Mission 04 suspicious activity outputs to build Power BI-ready datasets in
`dashboard/datasets/`.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


@dataclass
class Mission05Result:
    """Generated Power BI dataset paths and top-level KPI summary."""

    kpi_summary: dict[str, Any]
    output_paths: dict[str, Path]


def _pick_existing(primary: Path, *fallbacks: Path) -> Path:
    for candidate in (primary, *fallbacks):
        if candidate.is_file():
            return candidate
    return primary


def run_mission_05(
    customers_path: Path = PROJECT_ROOT / "final_handover" / "clean_customers.csv",
    accounts_path: Path = PROJECT_ROOT / "final_handover" / "clean_accounts.csv",
    branches_path: Path = PROJECT_ROOT / "final_handover" / "clean_branches.csv",
    transactions_path: Path = PROJECT_ROOT / "final_handover" / "final_transactions.csv",
    suspicious_path: Path = PROJECT_ROOT / "reports" / "mission_04" / "suspicious_transactions.csv",
    account_risk_path: Path = PROJECT_ROOT / "reports" / "mission_04" / "account_risk_summary.csv",
    rule_summary_path: Path = PROJECT_ROOT / "reports" / "mission_04" / "detection_rule_summary.csv",
    risk_class_path: Path = PROJECT_ROOT / "reports" / "mission_04" / "risk_classification_report.csv",
    output_dir: Path = PROJECT_ROOT / "dashboard" / "datasets",
) -> Mission05Result:
    """Generate all refresh-ready Power BI datasets from real pipeline outputs."""
    output_dir.mkdir(parents=True, exist_ok=True)
    customers_path = _pick_existing(customers_path, PROJECT_ROOT / "reports" / "mission_01" / "clean_customers.csv", PROJECT_ROOT / "output" / "final_handover" / "clean_customers.csv")
    accounts_path = _pick_existing(accounts_path, PROJECT_ROOT / "reports" / "mission_01" / "clean_accounts.csv", PROJECT_ROOT / "output" / "final_handover" / "clean_accounts.csv")
    branches_path = _pick_existing(branches_path, PROJECT_ROOT / "reports" / "mission_01" / "clean_branches.csv", PROJECT_ROOT / "output" / "final_handover" / "clean_branches.csv")
    transactions_path = _pick_existing(transactions_path, PROJECT_ROOT / "reports" / "mission_02" / "cleaned_transactions.csv", PROJECT_ROOT / "output" / "final_handover" / "final_transactions.csv")

    customers_df = pd.read_csv(customers_path, dtype=str, keep_default_na=False)
    accounts_df = pd.read_csv(accounts_path, dtype=str, keep_default_na=False)
    branches_df = pd.read_csv(branches_path, dtype=str, keep_default_na=False)
    tx_df = pd.read_csv(transactions_path, dtype=str, keep_default_na=False)

    susp_df = (
        pd.read_csv(suspicious_path, dtype=str, keep_default_na=False)
        if suspicious_path.is_file()
        else pd.DataFrame()
    )
    acct_risk_df = (
        pd.read_csv(account_risk_path, dtype=str, keep_default_na=False)
        if account_risk_path.is_file()
        else pd.DataFrame()
    )
    rule_df = (
        pd.read_csv(rule_summary_path, dtype=str, keep_default_na=False)
        if rule_summary_path.is_file()
        else pd.DataFrame()
    )
    risk_class_df = (
        pd.read_csv(risk_class_path, dtype=str, keep_default_na=False)
        if risk_class_path.is_file()
        else pd.DataFrame()
    )

    tx_df["amt"] = pd.to_numeric(tx_df["transaction_amount"], errors="coerce").fillna(0.0)
    tx_df["tx_type"] = tx_df["transaction_type"].str.strip().str.lower()
    tx_df["tx_mode"] = tx_df["transaction_mode"].str.strip().str.lower()
    tx_df["tx_status"] = tx_df["transaction_status"].str.strip().str.lower()
    tx_df["year_month"] = tx_df["transaction_date"].str.slice(0, 7)

    # Enrich transactions with customer & branch metadata for Power BI slicing
    tx_enriched = tx_df.merge(
        accounts_df[["account_id", "customer_id", "branch_name", "account_type"]],
        on="account_id",
        how="left",
    )

    # 1. KPI Summary
    total_tx = len(tx_df)
    total_debit = round(float(tx_df.loc[tx_df["tx_type"] == "debit", "amt"].sum()), 2)
    total_credit = round(float(tx_df.loc[tx_df["tx_type"] == "credit", "amt"].sum()), 2)
    failed_tx = int((tx_df["tx_status"] == "failed").sum())
    suspicious_tx_cnt = len(susp_df)
    high_risk_accts = (
        int((acct_risk_df["highest_risk_category"] == "High Risk").sum())
        if not acct_risk_df.empty
        else 0
    )

    kpi_summary = {
        "total_transaction_count": total_tx,
        "total_debit_amount": total_debit,
        "total_credit_amount": total_credit,
        "failed_transactions": failed_tx,
        "suspicious_transactions": suspicious_tx_cnt,
        "high_risk_accounts": high_risk_accts,
        "total_clean_customers": len(customers_df),
        "total_clean_accounts": len(accounts_df),
        "total_clean_branches": len(branches_df),
    }
    kpi_df = pd.DataFrame([{"kpi_name": k, "kpi_value": v} for k, v in kpi_summary.items()])

    # 2. Daily & Monthly trends
    daily_df = (
        tx_df.groupby("transaction_date", as_index=False)
        .agg(
            transaction_count=("transaction_id", "count"),
            debit_amount=("amt", lambda s: round(float(s[tx_df.loc[s.index, "tx_type"] == "debit"].sum()), 2)),
            credit_amount=("amt", lambda s: round(float(s[tx_df.loc[s.index, "tx_type"] == "credit"].sum()), 2)),
            failed_count=("tx_status", lambda s: int((s == "failed").sum())),
        )
        .sort_values("transaction_date")
    )
    monthly_df = (
        tx_df.groupby("year_month", as_index=False)
        .agg(
            transaction_count=("transaction_id", "count"),
            debit_amount=("amt", lambda s: round(float(s[tx_df.loc[s.index, "tx_type"] == "debit"].sum()), 2)),
            credit_amount=("amt", lambda s: round(float(s[tx_df.loc[s.index, "tx_type"] == "credit"].sum()), 2)),
            failed_count=("tx_status", lambda s: int((s == "failed").sum())),
        )
        .sort_values("year_month")
    )

    # 3. Top 10 Active Accounts
    top10_df = (
        tx_enriched.groupby(["account_id", "customer_id", "branch_name"], as_index=False)
        .agg(
            transaction_count=("transaction_id", "count"),
            total_amount=("amt", lambda s: round(float(s.sum()), 2)),
        )
        .sort_values(["transaction_count", "total_amount"], ascending=[False, False])
        .head(10)
    )

    # 4. Mode Analysis & Failed Analysis
    mode_df = (
        tx_df.groupby("tx_mode", as_index=False)
        .agg(
            transaction_count=("transaction_id", "count"),
            total_amount=("amt", lambda s: round(float(s.sum()), 2)),
            failed_count=("tx_status", lambda s: int((s == "failed").sum())),
        )
        .rename(columns={"tx_mode": "transaction_mode"})
        .sort_values("transaction_count", ascending=False)
    )
    failed_df = (
        tx_enriched[tx_enriched["tx_status"] == "failed"]
        .groupby(["account_id", "customer_id", "branch_name", "tx_mode"], as_index=False)
        .agg(
            failed_count=("transaction_id", "count"),
            failed_amount=("amt", lambda s: round(float(s.sum()), 2)),
        )
        .rename(columns={"tx_mode": "transaction_mode"})
        .sort_values(["failed_count", "failed_amount"], ascending=[False, False])
    )

    # 5. Branch-wise Activity
    branch_df = (
        branches_df[["branch_id", "branch_name", "city", "state"]]
        .merge(
            tx_enriched.groupby("branch_name", as_index=False).agg(
                transaction_count=("transaction_id", "count"),
                total_amount=("amt", lambda s: round(float(s.sum()), 2)),
                failed_count=("tx_status", lambda s: int((s == "failed").sum())),
            ),
            on="branch_name",
            how="left",
        )
        .fillna({"transaction_count": 0, "total_amount": 0.0, "failed_count": 0})
    )
    branch_df["transaction_count"] = branch_df["transaction_count"].astype(int)
    branch_df["failed_count"] = branch_df["failed_count"].astype(int)

    # 6. Transaction Investigation Table (joins alerts onto transactions + accounts for slicers)
    susp_lookup = (
        susp_df[["transaction_id", "detection_rule_id", "risk_category", "risk_score", "reason_for_flagging", "investigation_status", "source_stream"]]
        if not susp_df.empty
        else pd.DataFrame(columns=["transaction_id", "detection_rule_id", "risk_category", "risk_score", "reason_for_flagging", "investigation_status", "source_stream"])
    )
    investigation_df = tx_enriched.merge(
        susp_lookup[susp_lookup["source_stream"] == "FINAL_ACCEPTED"] if not susp_lookup.empty else susp_lookup,
        on="transaction_id",
        how="left",
    )
    investigation_df["detection_rule_id"] = investigation_df["detection_rule_id"].fillna("NONE")
    investigation_df["risk_category"] = investigation_df["risk_category"].fillna("Normal / Unflagged")
    investigation_df["risk_score"] = investigation_df["risk_score"].fillna("0")
    investigation_df["reason_for_flagging"] = investigation_df["reason_for_flagging"].fillna("")
    investigation_df["investigation_status"] = investigation_df["investigation_status"].fillna("No Alert")
    investigation_df["source_stream"] = investigation_df["source_stream"].fillna("FINAL_ACCEPTED")

    # Append ETL inactive/blocked stream alerts so Power BI investigators see R06 & R03 too
    if not susp_df.empty:
        extra_alerts = susp_df[susp_df["source_stream"] != "FINAL_ACCEPTED"].copy()
        if not extra_alerts.empty:
            extra_enriched = extra_alerts.merge(
                accounts_df[["account_id", "branch_name", "account_type"]],
                on="account_id",
                how="left",
            )
            extra_enriched["transaction_date"] = extra_enriched["transaction_datetime"].str.slice(0, 10)
            extra_enriched["transaction_time"] = extra_enriched["transaction_datetime"].str.slice(11, 19)
            extra_enriched["transaction_type"] = "review_stream"
            extra_enriched["transaction_mode"] = "review_stream"
            extra_enriched["merchant_name"] = ""
            extra_enriched["transaction_location"] = ""
            extra_enriched["transaction_status"] = "review_stream"
            extra_enriched["account_status"] = "inactive_or_blocked"
            extra_enriched["branch_name"] = extra_enriched["branch_name"].fillna("Unknown")
            extra_enriched["account_type"] = extra_enriched["account_type"].fillna("Unknown")
            cols = [
                "transaction_id", "account_id", "customer_id", "branch_name", "account_type",
                "transaction_date", "transaction_time", "transaction_type", "transaction_amount",
                "transaction_mode", "merchant_name", "transaction_location", "transaction_status",
                "account_status", "detection_rule_id", "risk_category", "risk_score",
                "reason_for_flagging", "investigation_status", "source_stream",
            ]
            investigation_df = pd.concat(
                [investigation_df[cols], extra_enriched[cols]], ignore_index=True
            )

    out_paths = {
        "kpi_summary": output_dir / "kpi_summary.csv",
        "daily_transaction_trends": output_dir / "daily_transaction_trends.csv",
        "monthly_transaction_trends": output_dir / "monthly_transaction_trends.csv",
        "top_10_active_accounts": output_dir / "top_10_active_accounts.csv",
        "transaction_mode_analysis": output_dir / "transaction_mode_analysis.csv",
        "failed_transaction_analysis": output_dir / "failed_transaction_analysis.csv",
        "branch_wise_activity": output_dir / "branch_wise_activity.csv",
        "risk_category_distribution": output_dir / "risk_category_distribution.csv",
        "suspicious_rule_distribution": output_dir / "suspicious_rule_distribution.csv",
        "transaction_investigation_table": output_dir / "transaction_investigation_table.csv",
        # Dimension & fact copies for clean Power BI star-schema import
        "dim_customers": output_dir / "dim_customers.csv",
        "dim_accounts": output_dir / "dim_accounts.csv",
        "dim_branches": output_dir / "dim_branches.csv",
        "fact_transactions": output_dir / "fact_transactions.csv",
    }

    kpi_df.to_csv(out_paths["kpi_summary"], index=False, encoding="utf-8")
    daily_df.to_csv(out_paths["daily_transaction_trends"], index=False, encoding="utf-8")
    monthly_df.to_csv(out_paths["monthly_transaction_trends"], index=False, encoding="utf-8")
    top10_df.to_csv(out_paths["top_10_active_accounts"], index=False, encoding="utf-8")
    mode_df.to_csv(out_paths["transaction_mode_analysis"], index=False, encoding="utf-8")
    failed_df.to_csv(out_paths["failed_transaction_analysis"], index=False, encoding="utf-8")
    branch_df.to_csv(out_paths["branch_wise_activity"], index=False, encoding="utf-8")
    risk_class_df.to_csv(out_paths["risk_category_distribution"], index=False, encoding="utf-8")
    rule_df.to_csv(out_paths["suspicious_rule_distribution"], index=False, encoding="utf-8")
    investigation_df.to_csv(out_paths["transaction_investigation_table"], index=False, encoding="utf-8")

    customers_df.to_csv(out_paths["dim_customers"], index=False, encoding="utf-8")
    accounts_df.to_csv(out_paths["dim_accounts"], index=False, encoding="utf-8")
    branches_df.to_csv(out_paths["dim_branches"], index=False, encoding="utf-8")
    tx_df[
        [
            "transaction_id", "account_id", "transaction_date", "transaction_time",
            "transaction_type", "transaction_amount", "transaction_mode",
            "merchant_name", "transaction_location", "transaction_status", "account_status",
        ]
    ].to_csv(out_paths["fact_transactions"], index=False, encoding="utf-8")

    return Mission05Result(kpi_summary=kpi_summary, output_paths=out_paths)


if __name__ == "__main__":
    res = run_mission_05()
    print("Mission 05 KPI Summary:", res.kpi_summary)
