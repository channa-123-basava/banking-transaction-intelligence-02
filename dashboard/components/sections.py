"""Modular Streamlit UI section renderers for all five dashboard views."""

from __future__ import annotations

import pandas as pd
import streamlit as st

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
from dashboard.utils.data_loader import RISK_DISCLAIMER, DashboardDataBundle


RULE_DESCRIPTIONS = {
    "R01": "High-Value Transaction exceeding configured threshold",
    "R02": "Rapid Consecutive Transactions within short minute interval",
    "R03": "High Daily Transaction Frequency (>10 transactions in one day)",
    "R04": "Geographical Anomaly across distant locations in short interval",
    "R05": "Repeated Failed Transactions Followed by Success",
    "R06": "Transaction Attempted on Inactive or Blocked Account",
    "R07": "Unusual Debit Spike compared to historical account debit mean",
}


def _recompute_rule_breakdown(filtered_inv: pd.DataFrame) -> pd.DataFrame:
    """Count individual R01..R07 alerts cleanly across streams without double-counting transactions."""
    rows = []
    flagged = filtered_inv[filtered_inv["is_flagged"]] if not filtered_inv.empty else pd.DataFrame()
    for rule_id, desc in RULE_DESCRIPTIONS.items():
        if flagged.empty:
            acc_cnt, rev_cnt, accts = 0, 0, 0
        else:
            has_rule = flagged["detection_rule_id"].str.contains(rf"\b{rule_id}\b", regex=True, na=False)
            sub = flagged[has_rule]
            acc_cnt = int((sub["source_stream"] == "FINAL_ACCEPTED").sum())
            rev_cnt = int((sub["source_stream"] == "ETL_INACTIVE_BLOCKED_REVIEW").sum())
            accts = int(sub["account_id"].nunique())
        rows.append(
            {
                "rule_id": rule_id,
                "description": desc,
                "final_accepted_alerts": acc_cnt,
                "inactive_blocked_stream_alerts": rev_cnt,
                "total_alerts": acc_cnt + rev_cnt,
                "unique_accounts_flagged": accts,
            }
        )
    return pd.DataFrame(rows)


def _recompute_risk_breakdown(filtered_inv: pd.DataFrame) -> pd.DataFrame:
    """Aggregate distinct flagged transactions per risk category (zero multi-rule double counting)."""
    if filtered_inv.empty:
        return pd.DataFrame(
            columns=["risk_category", "flagged_transaction_count", "unique_accounts_in_tier", "total_flagged_amount"]
        )
    flagged = filtered_inv[filtered_inv["is_flagged"]]
    if flagged.empty:
        return pd.DataFrame(
            columns=["risk_category", "flagged_transaction_count", "unique_accounts_in_tier", "total_flagged_amount"]
        )
    order = {"High Risk": 0, "Medium Risk": 1, "Low Risk": 2}
    agg = (
        flagged.groupby("risk_category_clean", as_index=False)
        .agg(
            flagged_transaction_count=("transaction_id", "nunique"),
            unique_accounts_in_tier=("account_id", "nunique"),
            total_flagged_amount=("transaction_amount_num", "sum"),
        )
        .rename(columns={"risk_category_clean": "risk_category"})
    )
    agg["sort_ord"] = agg["risk_category"].map(order).fillna(9)
    return agg.sort_values("sort_ord").drop(columns=["sort_ord"])


def render_executive_overview(
    bundle: DashboardDataBundle,
    filtered_fact: pd.DataFrame,
    filtered_inv: pd.DataFrame,
    kpis: dict,
) -> None:
    """Section 1: Executive Overview."""
    st.subheader("1. Executive Overview")
    st.caption(
        f"Data Sources: `dashboard/datasets/fact_transactions.csv` ({len(bundle.fact_transactions):,} accepted rows) "
        f"& `transaction_investigation_table.csv` ({len(bundle.transaction_investigation_table):,} total evaluated across both streams)."
    )

    r1_c1, r1_c2, r1_c3 = st.columns(3)
    r1_c1.metric(
        "Accepted Transactions",
        f"{kpis['accepted_transactions']:,}",
        delta=f"+{kpis['inactive_blocked_review']:,} review held",
        delta_color="off",
    )
    r1_c2.metric("Total Debit Amount", f"INR {kpis['debit_amount']:,.2f}")
    r1_c3.metric("Total Credit Amount", f"INR {kpis['credit_amount']:,.2f}")

    r2_c1, r2_c2, r2_c3 = st.columns(3)
    r2_c1.metric("Failed Transactions", f"{kpis['failed_transactions']:,}")
    r2_c2.metric(
        "Distinct Suspicious Tx",
        f"{kpis['distinct_suspicious_transactions']:,}",
        delta=f"{kpis['individual_rule_alerts']:,} rule triggers",
        delta_color="off",
    )
    r2_c3.metric(
        "High-Risk Accounts",
        f"{kpis['high_risk_accounts']:,}",
        delta=f"{kpis['unique_flagged_accounts']:,} total flagged",
        delta_color="off",
    )

    st.info(
        f"**Stream Separation & Count Integrity:** Accepted MySQL ledger (`FINAL_ACCEPTED` = **{kpis['accepted_transactions']:,}**) "
        f"is kept separate from blocked/inactive ETL review rows (`ETL_INACTIVE_BLOCKED_REVIEW` = **{kpis['inactive_blocked_review']:,}**). "
        f"Suspicious alerts highlight **{kpis['distinct_suspicious_transactions']:,} distinct transactions** triggering **{kpis['individual_rule_alerts']:,} individual rules**. "
        f"**{RISK_DISCLAIMER}**"
    )

    col_left, col_right = st.columns([3, 2])
    with col_left:
        if filtered_fact.empty:
            daily_agg = pd.DataFrame(columns=["transaction_date", "transaction_count", "debit_amount", "credit_amount"])
        else:
            daily_agg = (
                filtered_fact.groupby("transaction_date", as_index=False)
                .agg(
                    transaction_count=("transaction_id", "count"),
                    debit_amount=("transaction_amount_num", lambda s: float(s[filtered_fact.loc[s.index, "transaction_type_clean"] == "debit"].sum())),
                    credit_amount=("transaction_amount_num", lambda s: float(s[filtered_fact.loc[s.index, "transaction_type_clean"] == "credit"].sum())),
                )
                .sort_values("transaction_date")
            )
        st.plotly_chart(create_daily_trend_chart(daily_agg), width="stretch")

    with col_right:
        if filtered_fact.empty:
            monthly_agg = pd.DataFrame(columns=["year_month", "transaction_count", "debit_amount", "credit_amount"])
        else:
            tmp = filtered_fact.copy()
            tmp["year_month"] = tmp["transaction_date"].str.slice(0, 7)
            monthly_agg = (
                tmp.groupby("year_month", as_index=False)
                .agg(
                    transaction_count=("transaction_id", "count"),
                    debit_amount=("transaction_amount_num", lambda s: float(s[tmp.loc[s.index, "transaction_type_clean"] == "debit"].sum())),
                    credit_amount=("transaction_amount_num", lambda s: float(s[tmp.loc[s.index, "transaction_type_clean"] == "credit"].sum())),
                )
                .sort_values("year_month")
            )
        st.plotly_chart(create_monthly_trend_chart(monthly_agg), width="stretch")

    with st.expander("Automated Cross-Dataset Validation Report", expanded=False):
        val_df = pd.DataFrame([c.__dict__ for c in bundle.validation_checks])
        st.dataframe(val_df, width="stretch", hide_index=True)


def render_transaction_analytics(
    bundle: DashboardDataBundle,
    filtered_fact: pd.DataFrame,
) -> None:
    """Section 2: Transaction Analytics."""
    st.subheader("2. Transaction Analytics (Accepted Ledger Stream)")
    st.caption(
        "Source: `dashboard/datasets/fact_transactions.csv` merged with `dim_accounts.csv` and `dim_branches.csv` for dynamic branch filtering."
    )

    if filtered_fact.empty:
        st.warning("No accepted transactions match the active sidebar filter selection.")
        return

    mode_df = (
        filtered_fact.groupby("transaction_mode_clean", as_index=False)
        .agg(
            transaction_count=("transaction_id", "count"),
            total_amount=("transaction_amount_num", "sum"),
            failed_count=("transaction_status_clean", lambda s: int((s == "failed").sum())),
        )
        .rename(columns={"transaction_mode_clean": "transaction_mode"})
    )

    acct_branch = bundle.dim_accounts[["account_id", "customer_id", "branch_name"]].drop_duplicates("account_id")
    branch_meta = bundle.dim_branches[["branch_id", "branch_name", "city", "state"]].drop_duplicates("branch_name")
    fact_enriched = filtered_fact.merge(acct_branch, on="account_id", how="left", suffixes=("", "_acct"))
    if "branch_name_acct" in fact_enriched.columns:
        fact_enriched["branch_name"] = fact_enriched["branch_name"].fillna(fact_enriched["branch_name_acct"])
    fact_enriched = fact_enriched.merge(branch_meta, on="branch_name", how="left")

    branch_df = (
        fact_enriched.groupby(["branch_id", "branch_name", "city", "state"], as_index=False, dropna=False)
        .agg(
            transaction_count=("transaction_id", "count"),
            total_amount=("transaction_amount_num", "sum"),
            failed_count=("transaction_status_clean", lambda s: int((s == "failed").sum())),
        )
        .sort_values("transaction_count", ascending=False)
    )

    top10_df = (
        fact_enriched.groupby(["account_id", "customer_id", "branch_name"], as_index=False, dropna=False)
        .agg(
            transaction_count=("transaction_id", "count"),
            total_amount=("transaction_amount_num", "sum"),
        )
        .sort_values(["transaction_count", "total_amount"], ascending=[False, False])
        .head(10)
    )

    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(create_payment_mode_chart(mode_df), width="stretch")
    with c2:
        st.plotly_chart(create_top_accounts_chart(top10_df), width="stretch")

    st.plotly_chart(create_branch_activity_chart(branch_df), width="stretch")

    col_dl, _ = st.columns([1, 3])
    with col_dl:
        st.download_button(
            "Download Filtered Accepted Transactions CSV",
            data=filtered_fact.drop(columns=["transaction_dt", "transaction_amount_num"], errors="ignore").to_csv(index=False).encode("utf-8"),
            file_name="filtered_accepted_transactions.csv",
            mime="text/csv",
        )


def render_suspicious_monitoring(
    bundle: DashboardDataBundle,
    filtered_inv: pd.DataFrame,
    kpis: dict,
) -> None:
    """Section 3: Suspicious Activity Monitoring."""
    st.subheader("3. Suspicious Activity Monitoring (`R01`–`R07`)")
    st.caption(
        "Sources: `reports/mission_04/suspicious_transactions.csv`, `detection_rule_summary.csv`, "
        "and `dashboard/datasets/transaction_investigation_table.csv`."
    )
    st.warning(
        f"**Investigation Policy:** {RISK_DISCLAIMER} Multi-rule transactions are never double-counted in "
        f"transaction totals (**{kpis['distinct_suspicious_transactions']:,} distinct flagged transactions** vs "
        f"**{kpis['individual_rule_alerts']:,} individual rule alerts**)."
    )

    rule_df = _recompute_rule_breakdown(filtered_inv)
    col_chart, col_tbl = st.columns([3, 2])
    with col_chart:
        st.plotly_chart(create_rule_distribution_chart(rule_df), width="stretch")
    with col_tbl:
        st.markdown("**Seven-Rule Breakdown (`R01`–`R07`)**")
        st.dataframe(rule_df, width="stretch", hide_index=True)

    st.markdown("#### Detailed Transaction Investigation Table")
    search_term = st.text_input(
        "Search by Transaction ID, Account ID, Customer ID, Branch, or Rule Tag",
        value="",
        key="inv_search",
    ).strip().lower()
    only_flagged = st.checkbox("Show only flagged alerts (`High`, `Medium`, `Low Risk`)", value=True)

    view_df = filtered_inv.copy()
    if only_flagged:
        view_df = view_df[view_df["is_flagged"]]
    if search_term:
        cols_search = ["transaction_id", "account_id", "customer_id", "branch_name", "detection_rule_id", "reason_for_flagging"]
        search_mask = pd.Series(False, index=view_df.index)
        for col in cols_search:
            if col in view_df.columns:
                search_mask |= view_df[col].str.lower().str.contains(search_term, regex=False, na=False)
        view_df = view_df[search_mask]

    display_cols = [
        "transaction_id",
        "account_id",
        "customer_id",
        "branch_name",
        "transaction_date",
        "transaction_time",
        "transaction_type",
        "transaction_amount",
        "transaction_mode",
        "transaction_status",
        "account_status",
        "detection_rule_id",
        "risk_category",
        "risk_score",
        "source_stream",
        "reason_for_flagging",
    ]
    available_cols = [c for c in display_cols if c in view_df.columns]
    st.write(f"Showing **{len(view_df):,}** matching investigation records.")
    st.dataframe(view_df[available_cols], width="stretch", hide_index=True, height=420)

    st.download_button(
        "Download Filtered Investigation Table CSV",
        data=view_df[available_cols].to_csv(index=False).encode("utf-8"),
        file_name="filtered_investigation_records.csv",
        mime="text/csv",
    )


def render_risk_analysis(
    bundle: DashboardDataBundle,
    filtered_inv: pd.DataFrame,
    kpis: dict,
) -> None:
    """Section 4: Risk Analysis."""
    st.subheader("4. Risk Classification & Account Escalation Analysis")
    st.caption(
        "Sources: `reports/mission_04/risk_classification_report.csv` and `reports/mission_04/account_risk_summary.csv`."
    )

    risk_df = _recompute_risk_breakdown(filtered_inv)

    # Recompute account-level risk breakdown from the filtered flagged slice using highest observed risk score/tier
    flagged = filtered_inv[filtered_inv["is_flagged"]] if not filtered_inv.empty else pd.DataFrame()
    if flagged.empty:
        acct_risk_view = pd.DataFrame()
    else:
        acct_risk_view = (
            flagged.groupby(["account_id", "customer_id"], as_index=False)
            .agg(
                flagged_tx_count_num=("transaction_id", "nunique"),
                max_risk_score_num=("risk_score_num", "max"),
                total_flagged_amount_num=("transaction_amount_num", "sum"),
                source_streams=("source_stream", lambda s: "; ".join(sorted(set(s)))),
                rules_list=("detection_rule_id", lambda s: sorted({r.strip() for txt in s for r in str(txt).split(";") if r.strip() and r.strip() != "None"})),
            )
        )
        acct_risk_view["rules_triggered"] = acct_risk_view["rules_list"].map(lambda r: "; ".join(r))
        acct_risk_view["highest_risk_category"] = acct_risk_view["max_risk_score_num"].map(
            lambda sc: "High Risk" if sc >= 55 else ("Medium Risk" if sc >= 30 else "Low Risk")
        )
        acct_risk_view = acct_risk_view.drop(columns=["rules_list"]).sort_values(
            ["max_risk_score_num", "flagged_tx_count_num"], ascending=[False, False]
        )

    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(create_risk_category_chart(risk_df), width="stretch")
    with c2:
        st.plotly_chart(create_account_risk_scatter(acct_risk_view), width="stretch")

    st.markdown(
        f"**Account Risk Validation Note:** Across the full canonical dataset, `76` distinct accounts trigger alerts "
        f"(`6` High Risk, `63` Medium Risk, `7` Low Risk by `highest_risk_category`). Per-tier alert tables count "
        f"an account once inside each tier it touches (`6 + 66 + 8 = 80`). Filtered unique flagged accounts here: "
        f"**{kpis['unique_flagged_accounts']:,}** (`{kpis['high_risk_accounts']:,}` High Risk)."
    )

    if not acct_risk_view.empty:
        st.markdown("#### Prioritized Account Risk Queue")
        show_acct = acct_risk_view.rename(
            columns={
                "flagged_tx_count_num": "flagged_tx_count",
                "max_risk_score_num": "max_risk_score",
                "total_flagged_amount_num": "total_flagged_amount",
            }
        )
        st.dataframe(show_acct, width="stretch", hide_index=True, height=360)
        st.download_button(
            "Download Account Risk Summary CSV",
            data=show_acct.to_csv(index=False).encode("utf-8"),
            file_name="filtered_account_risk_summary.csv",
            mime="text/csv",
        )


def render_customer_and_branch_analytics(bundle: DashboardDataBundle) -> None:
    """Section 5: Customer and Branch Analytics."""
    st.subheader("5. Customer, Account & Branch Analytics")
    st.caption(
        "Sources: `dashboard/datasets/dim_customers.csv` (320), `dim_accounts.csv` (418), `dim_branches.csv` (12), "
        "plus `reports/mission_01/` preservation logs."
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Clean Customers", f"{len(bundle.dim_customers):,}")
    c2.metric("Clean Accounts", f"{len(bundle.dim_accounts):,}")
    c3.metric("Branches", f"{len(bundle.dim_branches):,}")
    neg_count = (
        int((bundle.dim_accounts["available_balance_num"] < 0).sum())
        if not bundle.dim_accounts.empty
        else 0
    )
    c4.metric("Overdraft Accounts Retained", f"{neg_count:,}")

    left, right = st.columns(2)
    with left:
        st.plotly_chart(create_customer_city_chart(bundle.dim_customers), width="stretch")
    with right:
        st.plotly_chart(create_account_status_chart(bundle.dim_accounts), width="stretch")

    st.markdown("#### Branch Performance Summary")
    if not bundle.branch_wise_activity.empty:
        st.dataframe(
            bundle.branch_wise_activity[
                ["branch_id", "branch_name", "city", "state", "transaction_count", "total_amount", "failed_count"]
            ],
            width="stretch",
            hide_index=True,
        )

    if not bundle.dataset_reconciliation_summary.empty:
        with st.expander("Pipeline Data Quality & Quarantine Preservation Summary", expanded=False):
            st.dataframe(bundle.dataset_reconciliation_summary, width="stretch", hide_index=True)
            if not bundle.quarantined_transactions.empty:
                st.markdown("**Quarantined Transactions Preserved Outside MySQL (`3` records):**")
                st.dataframe(bundle.quarantined_transactions, width="stretch", hide_index=True)
