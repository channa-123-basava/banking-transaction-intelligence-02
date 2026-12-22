"""Reusable Plotly visual builders for the Banking Transaction Intelligence Dashboard."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

RISK_COLOR_MAP = {
    "High Risk": "#DC2626",
    "Medium Risk": "#D97706",
    "Low Risk": "#2563EB",
    "None": "#64748B",
}

PALETTE = {
    "primary": "#0F172A",
    "accent": "#2563EB",
    "teal": "#0D9488",
    "amber": "#D97706",
    "crimson": "#DC2626",
    "slate": "#475569",
}


def _apply_clean_layout(fig: go.Figure, title: str, height: int = 410) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, x=0.02, y=0.96, font=dict(size=15, color="#0F172A")),
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
        font=dict(color="#0F172A", size=12),
        height=height,
        margin=dict(l=32, r=32, t=65, b=72),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.20,
            xanchor="center",
            x=0.5,
            font=dict(color="#0F172A"),
        ),
        hovermode="x unified" if len(fig.data) > 1 else "closest",
    )
    fig.update_xaxes(showgrid=False, tickfont=dict(color="#334155"), title_font=dict(color="#0F172A"))
    fig.update_yaxes(gridcolor="#E2E8F0", tickfont=dict(color="#334155"), title_font=dict(color="#0F172A"))
    return fig


def create_daily_trend_chart(daily_df: pd.DataFrame) -> go.Figure:
    """Line and bar combo chart for daily transaction volume and debit/credit totals."""
    if daily_df.empty:
        return _apply_clean_layout(go.Figure(), "Daily Transaction Trends (No Matching Data)")

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=daily_df["transaction_date"],
            y=daily_df["transaction_count"],
            name="Tx Count",
            marker_color="rgba(37, 99, 235, 0.35)",
            yaxis="y2",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=daily_df["transaction_date"],
            y=daily_df["debit_amount"],
            name="Debit (INR)",
            mode="lines",
            line=dict(color="#DC2626", width=2.2),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=daily_df["transaction_date"],
            y=daily_df["credit_amount"],
            name="Credit (INR)",
            mode="lines",
            line=dict(color="#0D9488", width=2.2),
        )
    )
    fig.update_layout(
        yaxis=dict(title="Amount (INR)"),
        yaxis2=dict(title="Tx Count", overlaying="y", side="right", showgrid=False),
    )
    return _apply_clean_layout(fig, "Daily Accepted Transaction Trends (INR & Count)")


def create_monthly_trend_chart(monthly_df: pd.DataFrame) -> go.Figure:
    """Grouped bar chart for monthly debit, credit, and transaction count."""
    if monthly_df.empty:
        return _apply_clean_layout(go.Figure(), "Monthly Transaction Trends (No Matching Data)")

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=monthly_df["year_month"],
            y=monthly_df["debit_amount"],
            name="Debit Amount (INR)",
            marker_color="#DC2626",
            text=monthly_df["debit_amount"].map(lambda v: f"₹{v:,.0f}"),
            textposition="outside",
        )
    )
    fig.add_trace(
        go.Bar(
            x=monthly_df["year_month"],
            y=monthly_df["credit_amount"],
            name="Credit Amount (INR)",
            marker_color="#0D9488",
            text=monthly_df["credit_amount"].map(lambda v: f"₹{v:,.0f}"),
            textposition="outside",
        )
    )
    fig.update_layout(barmode="group", yaxis_title="Amount (INR)", xaxis_title="Month")
    return _apply_clean_layout(fig, "Monthly Debit vs Credit Volume (Accepted Stream)")


def create_payment_mode_chart(mode_df: pd.DataFrame) -> go.Figure:
    """Payment channel mix and failed transactions chart."""
    if mode_df.empty:
        return _apply_clean_layout(go.Figure(), "Payment Mode Distribution (No Matching Data)")

    ordered = mode_df.sort_values("transaction_count", ascending=True)
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=ordered["transaction_mode"].str.upper(),
            x=ordered["transaction_count"],
            name="Total Accepted Tx",
            orientation="h",
            marker_color="#2563EB",
            text=ordered["transaction_count"],
            textposition="outside",
        )
    )
    fig.add_trace(
        go.Bar(
            y=ordered["transaction_mode"].str.upper(),
            x=ordered["failed_count"],
            name="Failed Tx",
            orientation="h",
            marker_color="#DC2626",
            text=ordered["failed_count"],
            textposition="outside",
        )
    )
    fig.update_layout(barmode="group", xaxis_title="Transaction Count", yaxis_title="Mode")
    return _apply_clean_layout(fig, "Payment Mode Distribution & Failures")


def create_branch_activity_chart(branch_df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart comparing branch transaction count & value."""
    if branch_df.empty:
        return _apply_clean_layout(go.Figure(), "Branch Activity (No Matching Data)")

    ordered = branch_df.sort_values("total_amount", ascending=True)
    fig = px.bar(
        ordered,
        y="branch_name",
        x="total_amount",
        color="transaction_count",
        orientation="h",
        color_continuous_scale="Blues",
        hover_data=["city", "state", "transaction_count", "failed_count"],
        labels={"total_amount": "Total Volume (INR)", "branch_name": "Branch", "transaction_count": "Tx Count"},
    )
    return _apply_clean_layout(fig, "Branch-Wise Transaction Activity (Accepted Stream)", height=430)


def create_top_accounts_chart(top10_df: pd.DataFrame) -> go.Figure:
    """Top 10 active accounts ranked by accepted transaction count."""
    if top10_df.empty:
        return _apply_clean_layout(go.Figure(), "Top 10 Active Accounts (No Matching Data)")

    ordered = top10_df.sort_values(["transaction_count", "total_amount"], ascending=[True, True])
    fig = px.bar(
        ordered,
        y="account_id",
        x="transaction_count",
        orientation="h",
        color="total_amount",
        color_continuous_scale="Teal",
        hover_data=["customer_id", "branch_name", "total_amount"],
        text="transaction_count",
        labels={"account_id": "Account ID", "transaction_count": "Accepted Tx Count", "total_amount": "Total (INR)"},
    )
    fig.update_traces(textposition="outside")
    return _apply_clean_layout(fig, "Top 10 Active Accounts (Accepted Transactions)")


def create_rule_distribution_chart(rule_df: pd.DataFrame) -> go.Figure:
    """Stacked bar chart separating accepted vs inactive/blocked individual rule triggers."""
    if rule_df.empty:
        return _apply_clean_layout(go.Figure(), "Detection Rule Distribution (No Matching Data)")

    ordered = rule_df.sort_values("rule_id", ascending=True)
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=ordered["rule_id"],
            y=ordered["final_accepted_alerts"],
            name="FINAL_ACCEPTED Stream",
            marker_color="#2563EB",
            text=ordered["final_accepted_alerts"],
            textposition="inside",
        )
    )
    fig.add_trace(
        go.Bar(
            x=ordered["rule_id"],
            y=ordered["inactive_blocked_stream_alerts"],
            name="ETL_INACTIVE_BLOCKED_REVIEW Stream",
            marker_color="#D97706",
            text=ordered["inactive_blocked_stream_alerts"],
            textposition="inside",
        )
    )
    fig.update_layout(
        barmode="stack",
        xaxis_title="Detection Rule (R01–R07)",
        yaxis_title="Individual Rule Trigger Count",
    )
    return _apply_clean_layout(
        fig,
        "Suspicious Rule Alerts by Stream (Sum = 286 Triggers across 255 Distinct Tx)",
        height=400,
    )


def create_risk_category_chart(risk_df: pd.DataFrame) -> go.Figure:
    """Donut chart showing distinct flagged transactions across High, Medium, Low Risk."""
    if risk_df.empty:
        return _apply_clean_layout(go.Figure(), "Risk Category Distribution (No Matching Data)")

    fig = px.pie(
        risk_df,
        names="risk_category",
        values="flagged_transaction_count",
        hole=0.52,
        color="risk_category",
        color_discrete_map=RISK_COLOR_MAP,
        hover_data=["total_flagged_amount"],
    )
    fig.update_traces(textinfo="label+value+percent")
    return _apply_clean_layout(fig, "Distinct Flagged Transactions by Risk Category")


def create_account_risk_scatter(acct_risk_df: pd.DataFrame) -> go.Figure:
    """Scatter plot of flagged accounts (Max Risk Score vs Total Flagged INR Amount)."""
    if acct_risk_df.empty:
        return _apply_clean_layout(go.Figure(), "Flagged Account Risk Profile (No Matching Data)")

    fig = px.scatter(
        acct_risk_df,
        x="flagged_tx_count_num",
        y="max_risk_score_num",
        size="total_flagged_amount_num",
        color="highest_risk_category",
        color_discrete_map=RISK_COLOR_MAP,
        hover_data=["account_id", "customer_id", "rules_triggered", "total_flagged_amount_num", "source_streams"],
        labels={
            "flagged_tx_count_num": "Flagged Transactions on Account",
            "max_risk_score_num": "Max Risk Score (0–100)",
            "highest_risk_category": "Account Max Risk Tier",
        },
    )
    return _apply_clean_layout(fig, "Account Risk Matrix (76 Distinct Flagged Accounts)", height=410)


def create_customer_city_chart(customers_df: pd.DataFrame) -> go.Figure:
    """Customer distribution by city & state."""
    if customers_df.empty:
        return _apply_clean_layout(go.Figure(), "Customer Geography (No Data)")

    city_counts = (
        customers_df.groupby(["city", "state"], as_index=False)
        .agg(customer_count=("customer_id", "count"))
        .sort_values("customer_count", ascending=True)
    )
    fig = px.bar(
        city_counts,
        y="city",
        x="customer_count",
        color="state",
        orientation="h",
        text="customer_count",
        labels={"city": "City", "customer_count": "Clean Customers", "state": "State"},
    )
    fig.update_traces(textposition="outside")
    return _apply_clean_layout(fig, "Clean Customer Distribution by City & State")


def create_account_status_chart(accounts_df: pd.DataFrame) -> go.Figure:
    """Account type & status breakdown from clean_accounts."""
    if accounts_df.empty:
        return _apply_clean_layout(go.Figure(), "Account Type & Status Breakdown (No Data)")

    summary = (
        accounts_df.groupby(["account_type", "account_status"], as_index=False)
        .agg(account_count=("account_id", "count"), total_balance=("available_balance_num", "sum"))
    )
    fig = px.bar(
        summary,
        x="account_type",
        y="account_count",
        color="account_status",
        barmode="group",
        text="account_count",
        hover_data=["total_balance"],
        labels={"account_type": "Account Type", "account_count": "Account Count", "account_status": "Status"},
    )
    fig.update_traces(textposition="outside")
    return _apply_clean_layout(fig, "Clean Accounts by Type & Status (418 Accounts)")
