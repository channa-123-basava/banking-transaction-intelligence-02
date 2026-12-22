"""Banking Transaction Intelligence — Interactive Streamlit Analytics Dashboard.

Launch with:
    powershell -ExecutionPolicy Bypass -File dashboard/run_dashboard.ps1
or directly:
    streamlit run dashboard/app.py
"""

from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.components.sections import (
    render_customer_and_branch_analytics,
    render_executive_overview,
    render_risk_analysis,
    render_suspicious_monitoring,
    render_transaction_analytics,
)
from dashboard.utils.data_loader import (
    RISK_DISCLAIMER,
    compute_filtered_kpis,
    filter_dashboard_frames,
    load_dashboard_data,
)


st.set_page_config(
    page_title="Banking Transaction Intelligence Dashboard",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(show_spinner=False)
def _cached_bundle():
    return load_dashboard_data()


def main() -> None:
    st.title("Banking Transaction Intelligence & Suspicious Activity Dashboard")
    st.markdown(
        "Automated analytics dashboard backed directly by verified outputs from Master Data Management, Transaction Processing and ETL, Banking Database Management, Suspicious Activity Detection, Risk Analysis, and Reporting."
    )

    bundle = _cached_bundle()

    if bundle.missing_files:
        st.error(
            "One or more expected datasets are missing. Missing files were NOT fabricated:\n\n"
            + "\n".join(f"- `{p}`" for p in bundle.missing_files)
        )
        if not bundle.is_core_ready:
            st.stop()

    if not bundle.all_validations_passed:
        failed_checks = [c for c in bundle.validation_checks if not c.passed]
        st.warning(
            "Cross-dataset validation reported mismatches:\n\n"
            + "\n".join(f"- **{c.check_name}**: expected `{c.expected_value}`, got `{c.actual_value}`" for c in failed_checks)
        )

    # Sidebar controls
    with st.sidebar:
        st.header("Global Filters")
        if st.button("Reload Datasets from Disk"):
            st.cache_data.clear()
            st.rerun()

        inv = bundle.transaction_investigation_table
        min_dt = inv["transaction_dt"].min().date()
        max_dt = inv["transaction_dt"].max().date()
        date_sel = st.date_input(
            "Transaction Date Range",
            value=(min_dt, max_dt),
            min_value=min_dt,
            max_value=max_dt,
        )
        start_dt, end_dt = (date_sel[0], date_sel[1]) if isinstance(date_sel, tuple) and len(date_sel) == 2 else (min_dt, max_dt)

        all_branches = sorted(inv["branch_name"].dropna().unique().tolist())
        sel_branches = st.multiselect("Branch", options=all_branches, default=all_branches)

        all_modes = sorted(inv["transaction_mode_clean"].dropna().unique().tolist())
        sel_modes = st.multiselect(
            "Payment Mode",
            options=all_modes,
            default=all_modes,
            format_func=lambda m: m.upper(),
        )

        preferred_risk_order = ["High Risk", "Medium Risk", "Low Risk", "Normal / Unflagged"]
        present_risks = set(inv["risk_category_clean"].dropna().unique().tolist())
        all_risks = [r for r in preferred_risk_order if r in present_risks] + sorted(present_risks - set(preferred_risk_order))
        sel_risks = st.multiselect("Risk Category", options=all_risks, default=all_risks)

        all_streams = ["FINAL_ACCEPTED", "ETL_INACTIVE_BLOCKED_REVIEW"]
        sel_streams = st.multiselect("Data Stream", options=all_streams, default=all_streams)

        excel_path = PROJECT_ROOT / "dashboard" / "Banking_Transaction_Intelligence_Dashboard.xlsx"
        st.divider()
        st.subheader("Workbook & Disclaimer")
        if excel_path.is_file():
            st.download_button(
                "Download Excel Dashboard (.xlsx)",
                data=excel_path.read_bytes(),
                file_name=excel_path.name,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        else:
            st.info("Run `dashboard/excel_generator.py` or `dashboard/run_dashboard.ps1` to generate the `.xlsx` workbook.")
        st.caption(f"**Notice:** {RISK_DISCLAIMER}")

    filtered_fact, filtered_inv = filter_dashboard_frames(
        bundle,
        start_date=pd.Timestamp(start_dt),
        end_date=pd.Timestamp(end_dt),
        branches=sel_branches,
        payment_modes=sel_modes,
        risk_categories=sel_risks,
        streams=sel_streams,
    )
    kpis = compute_filtered_kpis(filtered_fact, filtered_inv, bundle)

    section_tabs = st.tabs(
        [
            "1. Executive Overview",
            "2. Transaction Analytics",
            "3. Suspicious Activity Monitoring",
            "4. Risk Analysis",
            "5. Customer & Branch Analytics",
        ]
    )

    with section_tabs[0]:
        render_executive_overview(bundle, filtered_fact, filtered_inv, kpis)
    with section_tabs[1]:
        render_transaction_analytics(bundle, filtered_fact)
    with section_tabs[2]:
        render_suspicious_monitoring(bundle, filtered_inv, kpis)
    with section_tabs[3]:
        render_risk_analysis(bundle, filtered_inv, kpis)
    with section_tabs[4]:
        render_customer_and_branch_analytics(bundle)


if __name__ == "__main__":
    main()
