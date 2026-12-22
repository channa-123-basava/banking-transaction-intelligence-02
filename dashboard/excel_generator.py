"""Generate the multi-sheet Banking Transaction Intelligence Excel Dashboard."""

from __future__ import annotations

from pathlib import Path
import sys
from typing import Any, Optional

import pandas as pd
import xlsxwriter

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.utils.data_loader import (
    RISK_DISCLAIMER,
    DashboardDataBundle,
    compute_filtered_kpis,
    filter_dashboard_frames,
    load_dashboard_data,
)

DEFAULT_EXCEL_PATH = PROJECT_ROOT / "dashboard" / "Banking_Transaction_Intelligence_Dashboard.xlsx"


def _write_table(
    ws: xlsxwriter.worksheet.Worksheet,
    start_row: int,
    start_col: int,
    df: pd.DataFrame,
    formats: dict[str, Any],
    currency_cols: set[str] | None = None,
    int_cols: set[str] | None = None,
    pct_cols: set[str] | None = None,
    add_autofilter: bool = True,
) -> tuple[int, int]:
    """Write a DataFrame with styled header, typed numeric cells, and auto-sized columns."""
    currency_cols = currency_cols or set()
    int_cols = int_cols or set()
    pct_cols = pct_cols or set()

    if df.empty:
        ws.write(start_row, start_col, "No records available.", formats["note"])
        return start_row + 1, start_col + 1

    cols = list(df.columns)
    col_widths = [max(len(str(c)) + 4, 13) for c in cols]

    for j, col_name in enumerate(cols):
        ws.write(start_row, start_col + j, str(col_name), formats["header"])

    for i, (_, row) in enumerate(df.iterrows(), start=1):
        r_idx = start_row + i
        for j, col_name in enumerate(cols):
            raw_val = row[col_name]
            txt = "" if pd.isna(raw_val) else str(raw_val)
            col_widths[j] = min(max(col_widths[j], len(txt) + 3), 48)

            if col_name in currency_cols:
                num = pd.to_numeric(raw_val, errors="coerce")
                if pd.notna(num):
                    ws.write_number(r_idx, start_col + j, float(num), formats["currency"])
                    continue
            if col_name in int_cols:
                num = pd.to_numeric(raw_val, errors="coerce")
                if pd.notna(num):
                    ws.write_number(r_idx, start_col + j, float(num), formats["integer"])
                    continue
            if col_name in pct_cols:
                num = pd.to_numeric(raw_val, errors="coerce")
                if pd.notna(num):
                    ws.write_number(r_idx, start_col + j, float(num), formats["decimal"])
                    continue
            ws.write(r_idx, start_col + j, txt, formats["cell"])

    for j, w in enumerate(col_widths):
        ws.set_column(start_col + j, start_col + j, w)

    end_row = start_row + len(df)
    end_col = start_col + len(cols) - 1
    if add_autofilter:
        ws.autofilter(start_row, start_col, end_row, end_col)
    return end_row, end_col


def _apply_risk_formatting(
    ws: xlsxwriter.worksheet.Worksheet,
    first_row: int,
    last_row: int,
    col_idx: int,
    formats: dict[str, Any],
) -> None:
    if last_row < first_row:
        return
    for label, fmt_key in (
        ("High Risk", "high_risk"),
        ("Medium Risk", "medium_risk"),
        ("Low Risk", "low_risk"),
    ):
        ws.conditional_format(
            first_row,
            col_idx,
            last_row,
            col_idx,
            {
                "type": "text",
                "criteria": "containing",
                "value": label,
                "format": formats[fmt_key],
            },
        )


def generate_excel_dashboard(
    output_path: Path = DEFAULT_EXCEL_PATH,
    bundle: Optional[DashboardDataBundle] = None,
) -> Path:
    """Build all 8 worksheets of Banking_Transaction_Intelligence_Dashboard.xlsx."""
    data = bundle or load_dashboard_data()
    if not data.is_core_ready:
        raise FileNotFoundError(
            f"Cannot generate Excel workbook cleanly; missing datasets: {data.missing_files}"
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    _, all_inv = filter_dashboard_frames(data)
    kpis = compute_filtered_kpis(data.fact_transactions, all_inv, data)

    wb = xlsxwriter.Workbook(str(output_path), {"nan_inf_to_errors": True})

    formats = {
        "title": wb.add_format({"bold": True, "font_size": 16, "font_color": "#FFFFFF", "bg_color": "#0F172A", "valign": "vcenter"}),
        "subtitle": wb.add_format({"italic": True, "font_size": 10, "font_color": "#E2E8F0", "bg_color": "#1E293B", "valign": "vcenter"}),
        "section": wb.add_format({"bold": True, "font_size": 12, "font_color": "#0F172A", "bottom": 2, "bottom_color": "#2563EB"}),
        "kpi_label": wb.add_format({"bold": True, "font_size": 9, "font_color": "#475569", "bg_color": "#F1F5F9", "border": 1, "border_color": "#CBD5E1", "align": "center"}),
        "kpi_int": wb.add_format({"bold": True, "font_size": 14, "font_color": "#0F172A", "bg_color": "#FFFFFF", "border": 1, "border_color": "#CBD5E1", "align": "center", "num_format": "#,##0"}),
        "kpi_curr": wb.add_format({"bold": True, "font_size": 13, "font_color": "#0F172A", "bg_color": "#FFFFFF", "border": 1, "border_color": "#CBD5E1", "align": "center", "num_format": "₹#,##0.00"}),
        "header": wb.add_format({"bold": True, "font_size": 10, "font_color": "#FFFFFF", "bg_color": "#1E3A8A", "border": 1, "align": "center", "valign": "vcenter", "text_wrap": True}),
        "cell": wb.add_format({"font_size": 10, "border": 1, "border_color": "#E2E8F0", "valign": "vcenter"}),
        "integer": wb.add_format({"font_size": 10, "border": 1, "border_color": "#E2E8F0", "num_format": "#,##0", "valign": "vcenter"}),
        "currency": wb.add_format({"font_size": 10, "border": 1, "border_color": "#E2E8F0", "num_format": "₹#,##0.00", "valign": "vcenter"}),
        "decimal": wb.add_format({"font_size": 10, "border": 1, "border_color": "#E2E8F0", "num_format": "0.00", "valign": "vcenter"}),
        "note": wb.add_format({"italic": True, "font_size": 9, "font_color": "#7C2D12", "bg_color": "#FEF3C7", "border": 1, "border_color": "#F59E0B"}),
        "high_risk": wb.add_format({"bg_color": "#FEE2E2", "font_color": "#991B1B", "bold": True}),
        "medium_risk": wb.add_format({"bg_color": "#FEF3C7", "font_color": "#92400E", "bold": True}),
        "low_risk": wb.add_format({"bg_color": "#DBEAFE", "font_color": "#1E40AF", "bold": True}),
    }

    # ------------------------------------------------------------------
    # 1. Executive Dashboard
    # ------------------------------------------------------------------
    ws_exec = wb.add_worksheet("Executive Dashboard")
    ws_exec.hide_gridlines(2)
    ws_exec.merge_range(0, 0, 0, 7, "Banking Transaction Intelligence — Executive Dashboard", formats["title"])
    ws_exec.set_row(0, 30)
    ws_exec.merge_range(1, 0, 1, 7, f"Live CSV Reconciliation | {RISK_DISCLAIMER}", formats["subtitle"])
    ws_exec.set_row(1, 20)

    kpi_cards = [
        ("Accepted Transactions", kpis["accepted_transactions"], "kpi_int"),
        ("Inactive/Blocked Held (R06)", kpis["inactive_blocked_review"], "kpi_int"),
        ("Accepted Debit (INR)", kpis["debit_amount"], "kpi_curr"),
        ("Accepted Credit (INR)", kpis["credit_amount"], "kpi_curr"),
        ("Failed Transactions", kpis["failed_transactions"], "kpi_int"),
        ("Distinct Suspicious Tx", kpis["distinct_suspicious_transactions"], "kpi_int"),
        ("Individual Rule Alerts (R01-R07)", kpis["individual_rule_alerts"], "kpi_int"),
        ("High-Risk Accounts", kpis["high_risk_accounts"], "kpi_int"),
    ]
    for idx, (label, val, fmt_name) in enumerate(kpi_cards):
        r_base = 3 if idx < 4 else 6
        c_base = (idx % 4) * 2
        ws_exec.merge_range(r_base, c_base, r_base, c_base + 1, label, formats["kpi_label"])
        ws_exec.merge_range(r_base + 1, c_base, r_base + 1, c_base + 1, val, formats[fmt_name])
    ws_exec.set_row(4, 24)
    ws_exec.set_row(7, 24)

    ws_exec.write(9, 0, "Monthly Accepted Transaction Summary", formats["section"])
    m_cols = ["year_month", "transaction_count", "debit_amount", "credit_amount", "failed_count"]
    m_df = data.monthly_transaction_trends[m_cols].copy()
    m_end, _ = _write_table(
        ws_exec,
        10,
        0,
        m_df,
        formats,
        currency_cols={"debit_amount", "credit_amount"},
        int_cols={"transaction_count", "failed_count"},
        add_autofilter=False,
    )

    ws_exec.write(m_end + 2, 0, "Automated Cross-Dataset Validation Checks", formats["section"])
    val_df = pd.DataFrame([c.__dict__ for c in data.validation_checks])
    _write_table(ws_exec, m_end + 3, 0, val_df, formats, add_autofilter=False)

    ch_month = wb.add_chart({"type": "column"})
    ch_month.add_series({"name": "Debit (INR)", "categories": ["Executive Dashboard", 11, 0, m_end, 0], "values": ["Executive Dashboard", 11, 2, m_end, 2], "fill": {"color": "#DC2626"}})
    ch_month.add_series({"name": "Credit (INR)", "categories": ["Executive Dashboard", 11, 0, m_end, 0], "values": ["Executive Dashboard", 11, 3, m_end, 3], "fill": {"color": "#0D9488"}})
    ch_month.set_title({"name": "Monthly Debit vs Credit (Accepted)"})
    ch_month.set_size({"width": 520, "height": 280})
    ws_exec.insert_chart(9, 6, ch_month)

    # ------------------------------------------------------------------
    # 2. Transaction Analysis
    # ------------------------------------------------------------------
    ws_tx = wb.add_worksheet("Transaction Analysis")
    ws_tx.merge_range(0, 0, 0, 7, "Transaction Analytics — Modes, Branches, Top Accounts & Daily Trends", formats["title"])
    ws_tx.set_row(0, 26)
    ws_tx.write(2, 0, "Payment Mode Distribution (Accepted Stream)", formats["section"])
    pm_end, _ = _write_table(
        ws_tx,
        3,
        0,
        data.transaction_mode_analysis[["transaction_mode", "transaction_count", "total_amount", "failed_count"]],
        formats,
        currency_cols={"total_amount"},
        int_cols={"transaction_count", "failed_count"},
        add_autofilter=False,
    )

    ws_tx.write(pm_end + 2, 0, "Top 10 Active Accounts", formats["section"])
    top_end, _ = _write_table(
        ws_tx,
        pm_end + 3,
        0,
        data.top_10_active_accounts[["account_id", "customer_id", "branch_name", "transaction_count", "total_amount"]],
        formats,
        currency_cols={"total_amount"},
        int_cols={"transaction_count"},
        add_autofilter=False,
    )

    ws_tx.write(top_end + 2, 0, "Daily Transaction Trends (82 Dates)", formats["section"])
    _write_table(
        ws_tx,
        top_end + 3,
        0,
        data.daily_transaction_trends[["transaction_date", "transaction_count", "debit_amount", "credit_amount", "failed_count"]],
        formats,
        currency_cols={"debit_amount", "credit_amount"},
        int_cols={"transaction_count", "failed_count"},
        add_autofilter=True,
    )

    ch_mode = wb.add_chart({"type": "bar"})
    ch_mode.add_series({"name": "Tx Count", "categories": ["Transaction Analysis", 4, 0, pm_end, 0], "values": ["Transaction Analysis", 4, 1, pm_end, 1], "fill": {"color": "#2563EB"}})
    ch_mode.add_series({"name": "Failed Count", "categories": ["Transaction Analysis", 4, 0, pm_end, 0], "values": ["Transaction Analysis", 4, 3, pm_end, 3], "fill": {"color": "#DC2626"}})
    ch_mode.set_title({"name": "Payment Mode Distribution & Failures"})
    ch_mode.set_size({"width": 520, "height": 290})
    ws_tx.insert_chart(3, 6, ch_mode)

    ch_top = wb.add_chart({"type": "bar"})
    ch_top.add_series({"name": "Accepted Tx Count", "categories": ["Transaction Analysis", pm_end + 4, 0, top_end, 0], "values": ["Transaction Analysis", pm_end + 4, 3, top_end, 3], "fill": {"color": "#0D9488"}})
    ch_top.set_title({"name": "Top 10 Active Accounts"})
    ch_top.set_size({"width": 520, "height": 310})
    ws_tx.insert_chart(pm_end + 3, 6, ch_top)

    # ------------------------------------------------------------------
    # 3. Suspicious Activities
    # ------------------------------------------------------------------
    ws_susp = wb.add_worksheet("Suspicious Activities")
    ws_susp.merge_range(0, 0, 0, 11, "Suspicious Activity Monitoring — Rules R01-R07", formats["title"])
    ws_susp.set_row(0, 26)
    ws_susp.merge_range(
        1,
        0,
        1,
        11,
        f"Counts Reconciled: {kpis['distinct_suspicious_transactions']} Distinct Flagged Tx vs {kpis['individual_rule_alerts']} Individual Rule Alerts | {RISK_DISCLAIMER}",
        formats["note"],
    )

    ws_susp.write(3, 0, "Seven-Rule Summary (R01-R07)", formats["section"])
    rule_cols = ["rule_id", "description", "rule_weight", "final_accepted_alerts", "inactive_blocked_stream_alerts", "total_alerts", "unique_accounts_flagged", "evaluable_status"]
    rule_end, _ = _write_table(
        ws_susp,
        4,
        0,
        data.detection_rule_summary[rule_cols],
        formats,
        int_cols={"rule_weight", "final_accepted_alerts", "inactive_blocked_stream_alerts", "total_alerts", "unique_accounts_flagged"},
        add_autofilter=False,
    )

    ch_rule = wb.add_chart({"type": "column", "subtype": "stacked"})
    ch_rule.add_series({"name": "FINAL_ACCEPTED", "categories": ["Suspicious Activities", 5, 0, rule_end, 0], "values": ["Suspicious Activities", 5, 3, rule_end, 3], "fill": {"color": "#2563EB"}})
    ch_rule.add_series({"name": "ETL_INACTIVE_BLOCKED_REVIEW", "categories": ["Suspicious Activities", 5, 0, rule_end, 0], "values": ["Suspicious Activities", 5, 4, rule_end, 4], "fill": {"color": "#D97706"}})
    ch_rule.set_title({"name": "Rule Alerts by Stream (R01-R07)"})
    ch_rule.set_size({"width": 580, "height": 280})
    ws_susp.insert_chart(3, 9, ch_rule)

    ws_susp.write(rule_end + 3, 0, "Distinct Flagged Transactions Requiring Investigation (255 Rows)", formats["section"])
    susp_cols = ["transaction_id", "account_id", "customer_id", "transaction_amount", "transaction_datetime", "detection_rule_id", "risk_category", "risk_score", "source_stream", "investigation_status", "reason_for_flagging"]
    susp_end, _ = _write_table(
        ws_susp,
        rule_end + 4,
        0,
        data.suspicious_transactions[susp_cols],
        formats,
        currency_cols={"transaction_amount"},
        int_cols={"risk_score"},
        add_autofilter=True,
    )
    _apply_risk_formatting(ws_susp, rule_end + 5, susp_end, 6, formats)

    # ------------------------------------------------------------------
    # 4. Risk Analysis
    # ------------------------------------------------------------------
    ws_risk = wb.add_worksheet("Risk Analysis")
    ws_risk.merge_range(0, 0, 0, 7, "Risk Classification & Account Escalation Summary", formats["title"])
    ws_risk.set_row(0, 26)
    ws_risk.merge_range(1, 0, 1, 7, RISK_DISCLAIMER, formats["note"])

    ws_risk.write(3, 0, "Flagged Transactions by Risk Category", formats["section"])
    rc_cols = ["risk_category", "flagged_transaction_count", "unique_accounts_affected", "total_flagged_amount", "pct_of_alerts", "action_note"]
    rc_end, _ = _write_table(
        ws_risk,
        4,
        0,
        data.risk_classification_report[rc_cols],
        formats,
        currency_cols={"total_flagged_amount"},
        int_cols={"flagged_transaction_count", "unique_accounts_affected"},
        pct_cols={"pct_of_alerts"},
        add_autofilter=False,
    )
    _apply_risk_formatting(ws_risk, 5, rc_end, 0, formats)

    ch_risk = wb.add_chart({"type": "doughnut"})
    ch_risk.add_series({"name": "Flagged Transactions", "categories": ["Risk Analysis", 5, 0, rc_end, 0], "values": ["Risk Analysis", 5, 1, rc_end, 1], "data_labels": {"percentage": True, "category": True}})
    ch_risk.set_title({"name": "Risk Category Share (255 Flagged Tx)"})
    ch_risk.set_size({"width": 440, "height": 270})
    ws_risk.insert_chart(3, 7, ch_risk)

    ws_risk.write(rc_end + 3, 0, "Account Risk Summary (76 Distinct Flagged Accounts; 6 High Risk)", formats["section"])
    ar_cols = ["account_id", "customer_id", "flagged_tx_count", "max_risk_score", "highest_risk_category", "rules_triggered", "total_flagged_amount", "source_streams"]
    ar_end, _ = _write_table(
        ws_risk,
        rc_end + 4,
        0,
        data.account_risk_summary[ar_cols],
        formats,
        currency_cols={"total_flagged_amount"},
        int_cols={"flagged_tx_count", "max_risk_score"},
        add_autofilter=True,
    )
    _apply_risk_formatting(ws_risk, rc_end + 5, ar_end, 4, formats)
    ws_risk.conditional_format(rc_end + 5, 3, ar_end, 3, {"type": "data_bar", "bar_color": "#DC2626"})

    # ------------------------------------------------------------------
    # 5. Customer Analysis
    # ------------------------------------------------------------------
    ws_cust = wb.add_worksheet("Customer Analysis")
    ws_cust.merge_range(0, 0, 0, 6, "Customer & Account Master Analytics (320 Customers, 418 Accounts)", formats["title"])
    ws_cust.set_row(0, 26)
    ws_cust.write(2, 0, "Customer Count by City & State", formats["section"])
    city_df = (
        data.dim_customers.groupby(["city", "state"], as_index=False)
        .agg(customer_count=("customer_id", "count"))
        .sort_values("customer_count", ascending=False)
    )
    city_end, _ = _write_table(ws_cust, 3, 0, city_df, formats, int_cols={"customer_count"}, add_autofilter=False)

    ch_city = wb.add_chart({"type": "bar"})
    ch_city.add_series({"name": "Customers", "categories": ["Customer Analysis", 4, 0, city_end, 0], "values": ["Customer Analysis", 4, 2, city_end, 2], "fill": {"color": "#2563EB"}})
    ch_city.set_title({"name": "Clean Customers by City"})
    ch_city.set_size({"width": 480, "height": 290})
    ws_cust.insert_chart(3, 4, ch_city)

    ws_cust.write(city_end + 3, 0, "Clean Accounts Directory (Includes Preserved Overdrafts)", formats["section"])
    acc_cols = ["account_id", "customer_id", "account_type", "branch_name", "account_open_date", "account_status", "available_balance"]
    _write_table(
        ws_cust,
        city_end + 4,
        0,
        data.dim_accounts[acc_cols],
        formats,
        currency_cols={"available_balance"},
        add_autofilter=True,
    )

    # ------------------------------------------------------------------
    # 6. Branch Analysis
    # ------------------------------------------------------------------
    ws_br = wb.add_worksheet("Branch Analysis")
    ws_br.merge_range(0, 0, 0, 7, "Branch-Wise Banking Activity (12 Standardized Branches)", formats["title"])
    ws_br.set_row(0, 26)
    br_merged = data.branch_wise_activity.merge(
        data.dim_branches[["branch_id", "branch_manager"]],
        on="branch_id",
        how="left",
    )
    br_cols = ["branch_id", "branch_name", "city", "state", "branch_manager", "transaction_count", "total_amount", "failed_count"]
    br_end, _ = _write_table(
        ws_br,
        2,
        0,
        br_merged[br_cols],
        formats,
        currency_cols={"total_amount"},
        int_cols={"transaction_count", "failed_count"},
        add_autofilter=True,
    )
    ch_br = wb.add_chart({"type": "column"})
    ch_br.add_series({"name": "Total Accepted INR", "categories": ["Branch Analysis", 3, 1, br_end, 1], "values": ["Branch Analysis", 3, 6, br_end, 6], "fill": {"color": "#0D9488"}})
    ch_br.set_title({"name": "Branch Accepted Volume (INR)"})
    ch_br.set_size({"width": 660, "height": 320})
    ws_br.insert_chart(br_end + 3, 0, ch_br)

    # ------------------------------------------------------------------
    # 7. Data Quality
    # ------------------------------------------------------------------
    ws_dq = wb.add_worksheet("Data Quality")
    ws_dq.merge_range(0, 0, 0, 8, "Pipeline Data Quality, Quarantine & Record Reconciliation", formats["title"])
    ws_dq.set_row(0, 26)
    cur_r = 2

    if not data.dataset_reconciliation_summary.empty:
        ws_dq.write(cur_r, 0, "End-to-End Dataset Reconciliation", formats["section"])
        cur_r, _ = _write_table(
            ws_dq,
            cur_r + 1,
            0,
            data.dataset_reconciliation_summary,
            formats,
            int_cols={"stage_order", "input_count", "output_accepted_count", "removed_or_separated_count"},
            add_autofilter=False,
        )
        cur_r += 2

    if not data.invalid_master_records.empty:
        ws_dq.write(cur_r, 0, "Rejected Master Records (Excluded from MySQL)", formats["section"])
        cur_r, _ = _write_table(ws_dq, cur_r + 1, 0, data.invalid_master_records, formats, add_autofilter=False)
        cur_r += 2

    if not data.quarantined_transactions.empty:
        ws_dq.write(cur_r, 0, "Quarantined Transactions (Excluded from MySQL)", formats["section"])
        cur_r, _ = _write_table(
            ws_dq,
            cur_r + 1,
            0,
            data.quarantined_transactions,
            formats,
            currency_cols={"transaction_amount"},
            add_autofilter=False,
        )
        cur_r += 2

    ws_dq.write(cur_r, 0, "Loaded Dataset Inventory", formats["section"])
    _write_table(ws_dq, cur_r + 1, 0, pd.DataFrame(data.source_mapping), formats, int_cols={"rows", "columns"}, add_autofilter=False)

    # ------------------------------------------------------------------
    # 8. Raw Data
    # ------------------------------------------------------------------
    ws_raw = wb.add_worksheet("Raw Data")
    raw_cols = list(all_inv.columns)
    # Remove internal helper columns added during load normalization
    export_cols = [c for c in raw_cols if not c.endswith("_num") and not c.endswith("_clean") and c not in {"transaction_dt", "is_flagged"}]
    ws_raw.freeze_panes(1, 0)
    raw_end, _ = _write_table(
        ws_raw,
        0,
        0,
        all_inv[export_cols],
        formats,
        currency_cols={"transaction_amount"},
        int_cols={"risk_score"},
        add_autofilter=True,
    )
    if "risk_category" in export_cols:
        _apply_risk_formatting(ws_raw, 1, raw_end, export_cols.index("risk_category"), formats)

    wb.close()
    return output_path


if __name__ == "__main__":
    out = generate_excel_dashboard()
    print(f"Generated Excel Dashboard: {out}")
