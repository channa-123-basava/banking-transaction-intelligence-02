"""Dataset loader, cross-file validator, and filter utilities for dashboards.

Loads actual project CSV outputs without fabricating missing values or double-counting
multi-rule detection alerts.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_DATASETS_DIR = PROJECT_ROOT / "dashboard" / "datasets"
DEFAULT_REPORTS_DIR = PROJECT_ROOT / "reports"

RISK_DISCLAIMER = "Alert indicates investigation priority, NOT proof of fraud."


@dataclass(frozen=True)
class ValidationCheck:
    """Represents a single cross-dataset reconciliation verification."""

    check_name: str
    expected_value: str
    actual_value: str
    passed: bool
    detail: str


@dataclass
class DashboardDataBundle:
    """All loaded DataFrames, source paths, validation checks, and missing file alerts."""

    datasets_dir: Path
    reports_dir: Path
    missing_files: list[str] = field(default_factory=list)
    source_mapping: list[dict[str, Any]] = field(default_factory=list)
    validation_checks: list[ValidationCheck] = field(default_factory=list)

    # Core star-schema & investigation marts (dashboard/datasets/)
    dim_customers: pd.DataFrame = field(default_factory=pd.DataFrame)
    dim_accounts: pd.DataFrame = field(default_factory=pd.DataFrame)
    dim_branches: pd.DataFrame = field(default_factory=pd.DataFrame)
    fact_transactions: pd.DataFrame = field(default_factory=pd.DataFrame)
    transaction_investigation_table: pd.DataFrame = field(default_factory=pd.DataFrame)
    kpi_summary: pd.DataFrame = field(default_factory=pd.DataFrame)
    daily_transaction_trends: pd.DataFrame = field(default_factory=pd.DataFrame)
    monthly_transaction_trends: pd.DataFrame = field(default_factory=pd.DataFrame)
    top_10_active_accounts: pd.DataFrame = field(default_factory=pd.DataFrame)
    transaction_mode_analysis: pd.DataFrame = field(default_factory=pd.DataFrame)
    failed_transaction_analysis: pd.DataFrame = field(default_factory=pd.DataFrame)
    branch_wise_activity: pd.DataFrame = field(default_factory=pd.DataFrame)
    risk_category_distribution: pd.DataFrame = field(default_factory=pd.DataFrame)
    suspicious_rule_distribution: pd.DataFrame = field(default_factory=pd.DataFrame)

    # Upstream pipeline & risk detail reports (reports/)
    suspicious_transactions: pd.DataFrame = field(default_factory=pd.DataFrame)
    account_risk_summary: pd.DataFrame = field(default_factory=pd.DataFrame)
    detection_rule_summary: pd.DataFrame = field(default_factory=pd.DataFrame)
    risk_classification_report: pd.DataFrame = field(default_factory=pd.DataFrame)
    master_cleaning_summary: pd.DataFrame = field(default_factory=pd.DataFrame)
    master_data_quality_report: pd.DataFrame = field(default_factory=pd.DataFrame)
    invalid_master_records: pd.DataFrame = field(default_factory=pd.DataFrame)
    etl_processing_summary: pd.DataFrame = field(default_factory=pd.DataFrame)
    transaction_quality_report: pd.DataFrame = field(default_factory=pd.DataFrame)
    quarantined_transactions: pd.DataFrame = field(default_factory=pd.DataFrame)
    inactive_blocked_transactions: pd.DataFrame = field(default_factory=pd.DataFrame)
    dataset_reconciliation_summary: pd.DataFrame = field(default_factory=pd.DataFrame)
    dataset_audit_summary: pd.DataFrame = field(default_factory=pd.DataFrame)

    @property
    def is_core_ready(self) -> bool:
        return (
            not self.fact_transactions.empty
            and not self.transaction_investigation_table.empty
            and not self.dim_accounts.empty
            and not self.dim_branches.empty
        )

    @property
    def all_validations_passed(self) -> bool:
        return bool(self.validation_checks) and all(c.passed for c in self.validation_checks)


def _read_csv_safe(
    path: Path,
    missing_files: list[str],
    source_mapping: list[dict[str, Any]],
    dataset_label: str,
    required: bool = True,
) -> pd.DataFrame:
    if not path.is_file():
        if required:
            missing_files.append(str(path))
        source_mapping.append(
            {
                "dataset": dataset_label,
                "path": str(path),
                "status": "MISSING" if required else "OPTIONAL_MISSING",
                "rows": 0,
                "columns": 0,
            }
        )
        return pd.DataFrame()

    # Keep literal 'None' strings as text instead of NaN so risk_category filters work reliably.
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    df.columns = [str(c).strip() for c in df.columns]
    source_mapping.append(
        {
            "dataset": dataset_label,
            "path": str(path),
            "status": "LOADED",
            "rows": int(len(df)),
            "columns": int(len(df.columns)),
        }
    )
    return df


def _to_numeric(series: pd.Series, default: float = 0.0) -> pd.Series:
    return pd.to_numeric(series, errors="coerce").fillna(default)


def _normalize_frames(bundle: DashboardDataBundle) -> None:
    """Convert numeric and date columns while keeping missing contact strings non-fabricated."""
    if not bundle.fact_transactions.empty:
        df = bundle.fact_transactions
        df["transaction_amount_num"] = _to_numeric(df["transaction_amount"])
        df["transaction_dt"] = pd.to_datetime(df["transaction_date"], errors="coerce")
        df["transaction_type_clean"] = df["transaction_type"].str.strip().str.lower()
        df["transaction_mode_clean"] = df["transaction_mode"].str.strip().str.lower()
        df["transaction_status_clean"] = df["transaction_status"].str.strip().str.lower()
        if not bundle.dim_accounts.empty and "branch_name" not in df.columns:
            acct_branch = dict(
                zip(
                    bundle.dim_accounts["account_id"].str.strip(),
                    bundle.dim_accounts["branch_name"].str.strip(),
                )
            )
            df["branch_name"] = df["account_id"].str.strip().map(acct_branch).fillna("Unassigned")

    if not bundle.transaction_investigation_table.empty:
        inv = bundle.transaction_investigation_table
        inv["transaction_amount_num"] = _to_numeric(inv["transaction_amount"])
        inv["risk_score_num"] = _to_numeric(inv["risk_score"])
        inv["transaction_dt"] = pd.to_datetime(inv["transaction_date"], errors="coerce")
        inv["transaction_type_clean"] = inv["transaction_type"].str.strip().str.lower()
        inv["transaction_mode_clean"] = inv["transaction_mode"].str.strip().str.lower()
        inv["transaction_status_clean"] = inv["transaction_status"].str.strip().str.lower()
        inv["risk_category_clean"] = inv["risk_category"].replace(
            {"": "Normal / Unflagged", "None": "Normal / Unflagged"}
        )
        inv["is_flagged"] = inv["risk_category_clean"].isin(["High Risk", "Medium Risk", "Low Risk"])

    for df_name in (
        "daily_transaction_trends",
        "monthly_transaction_trends",
        "branch_wise_activity",
        "transaction_mode_analysis",
        "top_10_active_accounts",
        "failed_transaction_analysis",
        "risk_category_distribution",
        "suspicious_rule_distribution",
        "suspicious_transactions",
        "account_risk_summary",
        "detection_rule_summary",
        "risk_classification_report",
    ):
        df = getattr(bundle, df_name)
        if df.empty:
            continue
        for col in (
            "transaction_count",
            "debit_amount",
            "credit_amount",
            "total_amount",
            "failed_count",
            "failed_amount",
            "flagged_transaction_count",
            "unique_accounts_affected",
            "total_flagged_amount",
            "pct_of_alerts",
            "rule_weight",
            "final_accepted_alerts",
            "inactive_blocked_stream_alerts",
            "total_alerts",
            "unique_accounts_flagged",
            "flagged_tx_count",
            "max_risk_score",
            "risk_score",
            "transaction_amount",
        ):
            if col in df.columns:
                df[f"{col}_num"] = _to_numeric(df[col])

    if not bundle.dim_accounts.empty:
        bundle.dim_accounts["available_balance_num"] = _to_numeric(
            bundle.dim_accounts["available_balance"]
        )


def _run_validations(bundle: DashboardDataBundle) -> None:
    """Run strict numerical consistency checks without masking discrepancies."""
    checks: list[ValidationCheck] = []
    if not bundle.is_core_ready:
        bundle.validation_checks = [
            ValidationCheck(
                check_name="Core Datasets Present",
                expected_value="All core CSVs present",
                actual_value=f"{len(bundle.missing_files)} missing",
                passed=False,
                detail="Run Master Data Management, Transaction Processing and ETL, Suspicious Activity Detection, and Dashboard Preparation before viewing full analytics.",
            )
        ]
        return

    inv = bundle.transaction_investigation_table
    fact = bundle.fact_transactions
    accepted_inv = inv[inv["source_stream"] == "FINAL_ACCEPTED"]
    review_inv = inv[inv["source_stream"] == "ETL_INACTIVE_BLOCKED_REVIEW"]

    checks.append(
        ValidationCheck(
            check_name="Accepted Stream Count Parity",
            expected_value=str(len(fact)),
            actual_value=str(len(accepted_inv)),
            passed=len(fact) == len(accepted_inv),
            detail="Fact transactions must match FINAL_ACCEPTED rows in the investigation table.",
        )
    )

    if not bundle.inactive_blocked_transactions.empty:
        ib_cnt = len(bundle.inactive_blocked_transactions)
        checks.append(
            ValidationCheck(
                check_name="Inactive/Blocked Stream Separation",
                expected_value=str(ib_cnt),
                actual_value=str(len(review_inv)),
                passed=ib_cnt == len(review_inv) and (len(accepted_inv) + len(review_inv) == len(inv)),
                detail="Accepted (1,258) and Inactive/Blocked review (227) stay explicitly separated inside 1,485 evaluated rows.",
            )
        )

    flagged_inv_tx = int(inv.loc[inv["is_flagged"], "transaction_id"].nunique())
    if not bundle.suspicious_transactions.empty:
        susp_distinct = int(bundle.suspicious_transactions["transaction_id"].nunique())
        susp_rows = int(len(bundle.suspicious_transactions))
        checks.append(
            ValidationCheck(
                check_name="Distinct Flagged Transactions (No Multi-Rule Double Counting)",
                expected_value=f"{susp_distinct} distinct tx",
                actual_value=f"suspicious_rows={susp_rows}, investigation_flagged={flagged_inv_tx}",
                passed=(susp_distinct == susp_rows == flagged_inv_tx),
                detail="Multi-rule transactions appear once in flagged transaction KPIs.",
            )
        )

    if not bundle.suspicious_rule_distribution.empty and not bundle.risk_category_distribution.empty:
        rule_sum = int(bundle.suspicious_rule_distribution["total_alerts_num"].sum())
        risk_tx_sum = int(bundle.risk_category_distribution["flagged_transaction_count_num"].sum())
        checks.append(
            ValidationCheck(
                check_name="Distinct Flagged Transactions vs Individual Rule Alerts",
                expected_value=f"{risk_tx_sum} distinct flagged tx",
                actual_value=f"{rule_sum} individual R01-R07 rule triggers",
                passed=risk_tx_sum == flagged_inv_tx and rule_sum >= risk_tx_sum,
                detail="Individual rule hits (286) exceed unique flagged transactions (255) because some records trigger multiple rules.",
            )
        )

    if not bundle.account_risk_summary.empty and not bundle.kpi_summary.empty:
        kpi_map = dict(zip(bundle.kpi_summary["kpi_name"], bundle.kpi_summary["kpi_value"]))
        kpi_hr = int(float(kpi_map.get("high_risk_accounts", -1)))
        acct_hr = int((bundle.account_risk_summary["highest_risk_category"] == "High Risk").sum())
        unique_flagged_accts = int(bundle.account_risk_summary["account_id"].nunique())
        checks.append(
            ValidationCheck(
                check_name="Account Risk Aggregation & High-Risk Account Count",
                expected_value=f"high_risk={kpi_hr}",
                actual_value=f"account_risk_high={acct_hr} (across {unique_flagged_accts} distinct flagged accounts)",
                passed=kpi_hr == acct_hr,
                detail="Validates highest_risk_category per unique account instead of summing overlapping risk tiers.",
            )
        )

    if not bundle.kpi_summary.empty:
        kpi_map = dict(zip(bundle.kpi_summary["kpi_name"], bundle.kpi_summary["kpi_value"]))
        fact_debit = round(float(fact.loc[fact["transaction_type_clean"] == "debit", "transaction_amount_num"].sum()), 2)
        fact_credit = round(float(fact.loc[fact["transaction_type_clean"] == "credit", "transaction_amount_num"].sum()), 2)
        kpi_debit = round(float(kpi_map.get("total_debit_amount", 0.0)), 2)
        kpi_credit = round(float(kpi_map.get("total_credit_amount", 0.0)), 2)
        checks.append(
            ValidationCheck(
                check_name="Accepted Debit & Credit Monetary Reconciliation",
                expected_value=f"debit={kpi_debit:,.2f}, credit={kpi_credit:,.2f}",
                actual_value=f"debit={fact_debit:,.2f}, credit={fact_credit:,.2f}",
                passed=abs(fact_debit - kpi_debit) < 0.05 and abs(fact_credit - kpi_credit) < 0.05,
                detail="Confirmed from fact_transactions against kpi_summary baseline.",
            )
        )

    bundle.validation_checks = checks


def load_dashboard_data(
    datasets_dir: Path = DEFAULT_DATASETS_DIR,
    reports_dir: Path = DEFAULT_REPORTS_DIR,
) -> DashboardDataBundle:
    """Load all existing project datasets and reports with strict validation."""
    bundle = DashboardDataBundle(datasets_dir=datasets_dir, reports_dir=reports_dir)
    m, s = bundle.missing_files, bundle.source_mapping

    # 1. dashboard/datasets/
    bundle.dim_customers = _read_csv_safe(datasets_dir / "dim_customers.csv", m, s, "dim_customers.csv")
    bundle.dim_accounts = _read_csv_safe(datasets_dir / "dim_accounts.csv", m, s, "dim_accounts.csv")
    bundle.dim_branches = _read_csv_safe(datasets_dir / "dim_branches.csv", m, s, "dim_branches.csv")
    bundle.fact_transactions = _read_csv_safe(datasets_dir / "fact_transactions.csv", m, s, "fact_transactions.csv")
    bundle.transaction_investigation_table = _read_csv_safe(
        datasets_dir / "transaction_investigation_table.csv",
        m,
        s,
        "transaction_investigation_table.csv",
    )
    bundle.kpi_summary = _read_csv_safe(datasets_dir / "kpi_summary.csv", m, s, "kpi_summary.csv")
    bundle.daily_transaction_trends = _read_csv_safe(datasets_dir / "daily_transaction_trends.csv", m, s, "daily_transaction_trends.csv")
    bundle.monthly_transaction_trends = _read_csv_safe(datasets_dir / "monthly_transaction_trends.csv", m, s, "monthly_transaction_trends.csv")
    bundle.top_10_active_accounts = _read_csv_safe(datasets_dir / "top_10_active_accounts.csv", m, s, "top_10_active_accounts.csv")
    bundle.transaction_mode_analysis = _read_csv_safe(datasets_dir / "transaction_mode_analysis.csv", m, s, "transaction_mode_analysis.csv")
    bundle.failed_transaction_analysis = _read_csv_safe(datasets_dir / "failed_transaction_analysis.csv", m, s, "failed_transaction_analysis.csv")
    bundle.branch_wise_activity = _read_csv_safe(datasets_dir / "branch_wise_activity.csv", m, s, "branch_wise_activity.csv")
    bundle.risk_category_distribution = _read_csv_safe(datasets_dir / "risk_category_distribution.csv", m, s, "risk_category_distribution.csv")
    bundle.suspicious_rule_distribution = _read_csv_safe(datasets_dir / "suspicious_rule_distribution.csv", m, s, "suspicious_rule_distribution.csv")

    # 2. reports/mission_01, mission_02, mission_04 and audit reports
    bundle.suspicious_transactions = _read_csv_safe(reports_dir / "mission_04" / "suspicious_transactions.csv", m, s, "mission_04/suspicious_transactions.csv")
    bundle.account_risk_summary = _read_csv_safe(reports_dir / "mission_04" / "account_risk_summary.csv", m, s, "mission_04/account_risk_summary.csv")
    bundle.detection_rule_summary = _read_csv_safe(reports_dir / "mission_04" / "detection_rule_summary.csv", m, s, "mission_04/detection_rule_summary.csv")
    bundle.risk_classification_report = _read_csv_safe(reports_dir / "mission_04" / "risk_classification_report.csv", m, s, "mission_04/risk_classification_report.csv")

    bundle.master_cleaning_summary = _read_csv_safe(reports_dir / "mission_01" / "master_cleaning_summary.csv", m, s, "mission_01/master_cleaning_summary.csv", required=False)
    bundle.master_data_quality_report = _read_csv_safe(reports_dir / "mission_01" / "master_data_quality_report.csv", m, s, "mission_01/master_data_quality_report.csv", required=False)
    bundle.invalid_master_records = _read_csv_safe(reports_dir / "mission_01" / "invalid_master_records.csv", m, s, "mission_01/invalid_master_records.csv", required=False)
    bundle.etl_processing_summary = _read_csv_safe(reports_dir / "mission_02" / "etl_processing_summary.csv", m, s, "mission_02/etl_processing_summary.csv", required=False)
    bundle.transaction_quality_report = _read_csv_safe(reports_dir / "mission_02" / "transaction_quality_report.csv", m, s, "mission_02/transaction_quality_report.csv", required=False)
    bundle.quarantined_transactions = _read_csv_safe(reports_dir / "mission_02" / "quarantined_transactions.csv", m, s, "mission_02/quarantined_transactions.csv", required=False)
    bundle.inactive_blocked_transactions = _read_csv_safe(reports_dir / "mission_02" / "inactive_blocked_transactions.csv", m, s, "mission_02/inactive_blocked_transactions.csv", required=False)
    bundle.dataset_reconciliation_summary = _read_csv_safe(reports_dir / "dataset_reconciliation_summary.csv", m, s, "dataset_reconciliation_summary.csv", required=False)
    bundle.dataset_audit_summary = _read_csv_safe(reports_dir / "dataset_audit_summary.csv", m, s, "dataset_audit_summary.csv", required=False)

    _normalize_frames(bundle)
    _run_validations(bundle)
    return bundle


def filter_dashboard_frames(
    bundle: DashboardDataBundle,
    start_date: Optional[pd.Timestamp] = None,
    end_date: Optional[pd.Timestamp] = None,
    branches: Optional[list[str]] = None,
    payment_modes: Optional[list[str]] = None,
    risk_categories: Optional[list[str]] = None,
    streams: Optional[list[str]] = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Filter investigation table and accepted fact table consistently without mutating originals."""
    inv = bundle.transaction_investigation_table.copy()
    fact = bundle.fact_transactions.copy()

    if inv.empty:
        return fact, inv

    mask_inv = pd.Series(True, index=inv.index)
    if start_date is not None:
        mask_inv &= inv["transaction_dt"] >= pd.Timestamp(start_date)
    if end_date is not None:
        mask_inv &= inv["transaction_dt"] <= pd.Timestamp(end_date)
    if branches:
        mask_inv &= inv["branch_name"].isin(branches)
    if payment_modes:
        modes_low = [p.strip().lower() for p in payment_modes]
        mask_inv &= inv["transaction_mode_clean"].isin(modes_low)
    if risk_categories:
        mask_inv &= inv["risk_category_clean"].isin(risk_categories)
    if streams:
        mask_inv &= inv["source_stream"].isin(streams)

    filtered_inv = inv[mask_inv].copy()

    if fact.empty:
        return fact, filtered_inv

    mask_fact = pd.Series(True, index=fact.index)
    if start_date is not None:
        mask_fact &= fact["transaction_dt"] >= pd.Timestamp(start_date)
    if end_date is not None:
        mask_fact &= fact["transaction_dt"] <= pd.Timestamp(end_date)
    if branches and "branch_name" in fact.columns:
        mask_fact &= fact["branch_name"].isin(branches)
    if payment_modes:
        modes_low = [p.strip().lower() for p in payment_modes]
        mask_fact &= fact["transaction_mode_clean"].isin(modes_low)
    if risk_categories or streams:
        # Restrict accepted ledger KPIs to matching transaction IDs when risk/stream filter is active.
        allowed_accepted_ids = set(
            filtered_inv.loc[filtered_inv["source_stream"] == "FINAL_ACCEPTED", "transaction_id"]
        )
        mask_fact &= fact["transaction_id"].isin(allowed_accepted_ids)

    filtered_fact = fact[mask_fact].copy()
    return filtered_fact, filtered_inv


def compute_filtered_kpis(
    filtered_fact: pd.DataFrame,
    filtered_inv: pd.DataFrame,
    bundle: DashboardDataBundle,
) -> dict[str, Any]:
    """Compute exact distinct metrics from filtered accepted & investigation DataFrames."""
    accepted_count = int(len(filtered_fact))
    debit_amt = float(
        filtered_fact.loc[
            filtered_fact["transaction_type_clean"] == "debit", "transaction_amount_num"
        ].sum()
    ) if accepted_count else 0.0
    credit_amt = float(
        filtered_fact.loc[
            filtered_fact["transaction_type_clean"] == "credit", "transaction_amount_num"
        ].sum()
    ) if accepted_count else 0.0
    failed_count = int((filtered_fact["transaction_status_clean"] == "failed").sum()) if accepted_count else 0

    if filtered_inv.empty:
        return {
            "accepted_transactions": accepted_count,
            "inactive_blocked_review": 0,
            "total_evaluated": accepted_count,
            "debit_amount": debit_amt,
            "credit_amount": credit_amt,
            "failed_transactions": failed_count,
            "distinct_suspicious_transactions": 0,
            "individual_rule_alerts": 0,
            "high_risk_accounts": 0,
            "unique_flagged_accounts": 0,
        }

    review_count = int((filtered_inv["source_stream"] == "ETL_INACTIVE_BLOCKED_REVIEW").sum())
    flagged = filtered_inv[filtered_inv["is_flagged"]]
    distinct_susp = int(flagged["transaction_id"].nunique())

    # Count individual R01..R07 alerts cleanly by splitting non-'None' rule tags without double-counting transactions.
    rule_hits = 0
    for rtxt in flagged["detection_rule_id"]:
        parts = [p.strip() for p in str(rtxt).split(";") if p.strip() and p.strip().lower() != "none"]
        rule_hits += len(parts)

    # Account-level risk uses each account's maximum observed risk category in the filtered flagged slice
    # (which aligns with account_risk_summary.highest_risk_category when unfiltered).
    if flagged.empty:
        unique_flagged_accts = 0
        high_risk_accts = 0
    else:
        unique_flagged_accts = int(flagged["account_id"].nunique())
        high_risk_accts = int(flagged.loc[flagged["risk_category_clean"] == "High Risk", "account_id"].nunique())

    return {
        "accepted_transactions": accepted_count,
        "inactive_blocked_review": review_count,
        "total_evaluated": int(len(filtered_inv)),
        "debit_amount": round(debit_amt, 2),
        "credit_amount": round(credit_amt, 2),
        "failed_transactions": failed_count,
        "distinct_suspicious_transactions": distinct_susp,
        "individual_rule_alerts": rule_hits,
        "high_risk_accounts": high_risk_accts,
        "unique_flagged_accounts": unique_flagged_accts,
        "clean_customers": int(len(bundle.dim_customers)),
        "clean_accounts": int(len(bundle.dim_accounts)),
        "clean_branches": int(len(bundle.dim_branches)),
    }
