"""Automated Unit & Integration Tests — Interactive Web Dashboard & Excel Workbook."""

from __future__ import annotations

from pathlib import Path

import openpyxl
import pandas as pd
from streamlit.testing.v1 import AppTest

from dashboard.components.charts import (
    create_account_risk_scatter,
    create_account_status_chart,
    create_branch_activity_chart,
    create_customer_city_chart,
    create_daily_trend_chart,
    create_monthly_trend_chart,
    create_payment_mode_chart,
    create_risk_category_chart,
    create_rule_distribution_chart,
    create_top_accounts_chart,
)
from dashboard.components.sections import _recompute_risk_breakdown, _recompute_rule_breakdown
from dashboard.excel_generator import generate_excel_dashboard
from dashboard.utils.data_loader import (
    compute_filtered_kpis,
    filter_dashboard_frames,
    load_dashboard_data,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_dashboard_data_load_and_validations() -> None:
    """Validates accurate KPI counts, stream separation (1258 vs 227), and rule vs flagged deduplication (255 vs 286)."""
    bundle = load_dashboard_data()
    assert bundle.is_core_ready is True
    assert bundle.missing_files == []
    assert bundle.all_validations_passed is True

    _, all_inv = filter_dashboard_frames(bundle)
    kpis = compute_filtered_kpis(bundle.fact_transactions, all_inv, bundle)

    assert kpis["accepted_transactions"] == 1258
    assert kpis["inactive_blocked_review"] == 227
    assert kpis["total_evaluated"] == 1485
    assert kpis["debit_amount"] == 2481814.84
    assert kpis["credit_amount"] == 884042.03
    assert kpis["failed_transactions"] == 108
    assert kpis["distinct_suspicious_transactions"] == 255
    assert kpis["individual_rule_alerts"] == 286
    assert kpis["high_risk_accounts"] == 6
    assert kpis["unique_flagged_accounts"] == 76

    rules_df = _recompute_rule_breakdown(all_inv)
    assert len(rules_df) == 7
    assert int(rules_df["total_alerts"].sum()) == 286

    risk_df = _recompute_risk_breakdown(all_inv)
    assert int(risk_df["flagged_transaction_count"].sum()) == 255


def test_missing_datasets_warning_without_fabrication(tmp_path: Path) -> None:
    """Confirms missing dataset directory emits missing file paths and refuses to invent data."""
    empty_ds = tmp_path / "missing_datasets"
    empty_rep = tmp_path / "missing_reports"
    empty_ds.mkdir()
    empty_rep.mkdir()

    bundle = load_dashboard_data(datasets_dir=empty_ds, reports_dir=empty_rep)
    assert bundle.is_core_ready is False
    assert len(bundle.missing_files) >= 10
    assert bundle.all_validations_passed is False


def test_dashboard_filters_and_plotly_charts() -> None:
    """Tests date, branch, mode, risk, and stream filtering along with Plotly figure generation."""
    bundle = load_dashboard_data()

    # Filter specifically to High Risk accepted stream in UPI mode
    f_fact, f_inv = filter_dashboard_frames(
        bundle,
        start_date=pd.Timestamp("2026-10-01"),
        end_date=pd.Timestamp("2026-12-31"),
        payment_modes=["upi"],
        risk_categories=["High Risk"],
        streams=["FINAL_ACCEPTED"],
    )
    kpis = compute_filtered_kpis(f_fact, f_inv, bundle)
    assert kpis["accepted_transactions"] == len(f_fact)
    assert kpis["inactive_blocked_review"] == 0
    assert kpis["distinct_suspicious_transactions"] == len(f_inv)
    assert kpis["individual_rule_alerts"] >= kpis["distinct_suspicious_transactions"]

    # Filter to an impossible date range -> all charts still build safely without exceptions
    e_fact, e_inv = filter_dashboard_frames(
        bundle,
        start_date=pd.Timestamp("2099-01-01"),
        end_date=pd.Timestamp("2099-01-02"),
    )
    assert e_fact.empty and e_inv.empty

    # Verify all chart builders on canonical datasets
    figs = [
        create_daily_trend_chart(bundle.daily_transaction_trends.rename(columns={"debit_amount_num": "debit", "transaction_count_num": "cnt"}).assign(
            transaction_count=bundle.daily_transaction_trends["transaction_count_num"],
            debit_amount=bundle.daily_transaction_trends["debit_amount_num"],
            credit_amount=bundle.daily_transaction_trends["credit_amount_num"],
        )),
        create_monthly_trend_chart(bundle.monthly_transaction_trends.assign(
            debit_amount=bundle.monthly_transaction_trends["debit_amount_num"],
            credit_amount=bundle.monthly_transaction_trends["credit_amount_num"],
        )),
        create_payment_mode_chart(bundle.transaction_mode_analysis.assign(
            transaction_count=bundle.transaction_mode_analysis["transaction_count_num"],
            failed_count=bundle.transaction_mode_analysis["failed_count_num"],
        )),
        create_branch_activity_chart(bundle.branch_wise_activity.assign(
            total_amount=bundle.branch_wise_activity["total_amount_num"],
            transaction_count=bundle.branch_wise_activity["transaction_count_num"],
        )),
        create_top_accounts_chart(bundle.top_10_active_accounts.assign(
            transaction_count=bundle.top_10_active_accounts["transaction_count_num"],
            total_amount=bundle.top_10_active_accounts["total_amount_num"],
        )),
        create_rule_distribution_chart(_recompute_rule_breakdown(bundle.transaction_investigation_table)),
        create_risk_category_chart(_recompute_risk_breakdown(bundle.transaction_investigation_table)),
        create_account_risk_scatter(bundle.account_risk_summary),
        create_customer_city_chart(bundle.dim_customers),
        create_account_status_chart(bundle.dim_accounts),
    ]
    for fig in figs:
        assert len(fig.data) >= 1


def test_excel_dashboard_generation_8_sheets_and_values(tmp_path: Path) -> None:
    """Generates Excel workbook and verifies all 8 sheet names, KPI cells, tables, and embedded charts."""
    out_xlsx = tmp_path / "test_dashboard.xlsx"
    generated = generate_excel_dashboard(output_path=out_xlsx)
    assert generated.is_file()

    wb = openpyxl.load_workbook(generated, data_only=False)
    expected_sheets = [
        "Executive Dashboard",
        "Transaction Analysis",
        "Suspicious Activities",
        "Risk Analysis",
        "Customer Analysis",
        "Branch Analysis",
        "Data Quality",
        "Raw Data",
    ]
    assert wb.sheetnames == expected_sheets

    ws_exec = wb["Executive Dashboard"]
    assert ws_exec["A5"].value == 1258.0
    assert ws_exec["C5"].value == 227.0
    assert ws_exec["E5"].value == 2481814.84
    assert ws_exec["G5"].value == 884042.03
    assert ws_exec["A8"].value == 108.0
    assert ws_exec["C8"].value == 255.0
    assert ws_exec["E8"].value == 286.0
    assert ws_exec["G8"].value == 6.0

    # Raw Data: header + 1485 records = 1486 rows
    assert wb["Raw Data"].max_row == 1486
    assert len(ws_exec._charts) >= 1
    assert len(wb["Suspicious Activities"]._charts) >= 1
    assert len(wb["Risk Analysis"]._charts) >= 1


def test_streamlit_app_renders_cleanly_via_apptest() -> None:
    """Executes dashboard/app.py end-to-end inside Streamlit AppTest with zero exceptions."""
    at = AppTest.from_file(str(PROJECT_ROOT / "dashboard" / "app.py"), default_timeout=30)
    at.run()
    assert not at.exception
    assert len(at.tabs) == 5
    # Verify exact headline KPI card values inside Executive Overview
    metric_vals = {m.label: m.value for m in at.metric}
    assert metric_vals["Accepted Transactions"] == "1,258"
    assert metric_vals["Total Debit Amount"] == "INR 2,481,814.84"
    assert metric_vals["Total Credit Amount"] == "INR 884,042.03"
    assert metric_vals["Failed Transactions"] == "108"
    assert metric_vals["Distinct Suspicious Tx"] == "255"
    assert metric_vals["High-Risk Accounts"] == "6"
