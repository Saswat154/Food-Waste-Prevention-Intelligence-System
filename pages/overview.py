"""
Overview Dashboard page for WasteWise AI.
All KPIs and charts are computed dynamically from actual application data.
"""

import plotly.express as px
import streamlit as st
from agents.waste_risk_agent import classify_risk
from services.inventory_service import get_inventory_df
from services.recommendation_service import generate_recommendations


def render():
    st.title("📊 Overview Dashboard")
    df = get_inventory_df()

    if st.session_state.get("is_demo_data", True):
        st.info("ℹ️ **Demo Data Active**: Upload a CSV or add products in Inventory Management to replace demo records.")

    if df.empty:
        st.warning("No inventory data available. Please add products or upload a CSV.")
        return

    df["risk_level"] = df.apply(
        lambda r: classify_risk(int(r["days_left"]), float(r["predicted_unsold"]), float(r["quantity"])),
        axis=1,
    )

    total_products = len(df)
    total_qty = float(df["quantity"].sum())
    inv_value = float(df["inventory_value"].sum())
    near_expiry = int((df["days_left"] <= 2).sum())
    high_risk = int(df["risk_level"].isin(["HIGH", "CRITICAL"]).sum())
    unsold_qty = float(df["predicted_unsold"].sum())
    est_loss = float(df["estimated_loss"].sum())
    potential_reduction = round(est_loss * 0.60, 2)

    # KPI Row 1
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(f'<div class="kpi-card"><div class="kpi-label">Total Products</div><div class="kpi-value">{total_products}</div></div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="kpi-card"><div class="kpi-label">Total Stock Qty</div><div class="kpi-value">{total_qty:,.0f}</div></div>', unsafe_allow_html=True)
    c3.markdown(f'<div class="kpi-card"><div class="kpi-label">Inventory Value</div><div class="kpi-value">${inv_value:,.2f}</div></div>', unsafe_allow_html=True)
    c4.markdown(f'<div class="kpi-card"><div class="kpi-label">Near Expiry (≤2d)</div><div class="kpi-value">{near_expiry}</div><div class="kpi-delta delta-warning">Requires attention</div></div>', unsafe_allow_html=True)

    # KPI Row 2
    c5, c6, c7, c8 = st.columns(4)
    c5.markdown(f'<div class="kpi-card"><div class="kpi-label">High-Risk Products</div><div class="kpi-value">{high_risk}</div><div class="kpi-delta delta-danger">HIGH / CRITICAL</div></div>', unsafe_allow_html=True)
    c6.markdown(f'<div class="kpi-card"><div class="kpi-label">Predicted Unsold</div><div class="kpi-value">{unsold_qty:,.0f}</div></div>', unsafe_allow_html=True)
    c7.markdown(f'<div class="kpi-card"><div class="kpi-label">Est. Financial Loss</div><div class="kpi-value">${est_loss:,.2f}</div></div>', unsafe_allow_html=True)
    c8.markdown(f'<div class="kpi-card"><div class="kpi-label">Potential Waste Reduction</div><div class="kpi-value">${potential_reduction:,.2f}</div><div class="kpi-delta delta-positive">~60% recoverable</div></div>', unsafe_allow_html=True)

    # Charts
    col_a, col_b = st.columns(2)
    with col_a:
        cat_df = df.groupby("category", as_index=False)["inventory_value"].sum()
        fig_cat = px.bar(
            cat_df,
            x="category",
            y="inventory_value",
            title="Inventory Value by Category",
            color="category",
            template="plotly_dark",
        )
        fig_cat.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
        st.plotly_chart(fig_cat, use_container_width=True)

    with col_b:
        risk_counts = df["risk_level"].value_counts().reset_index()
        risk_counts.columns = ["risk_level", "count"]
        fig_risk = px.pie(
            risk_counts,
            names="risk_level",
            values="count",
            title="Food Waste Risk Distribution",
            color="risk_level",
            color_discrete_map={"LOW": "#10B981", "MEDIUM": "#F59E0B", "HIGH": "#F97316", "CRITICAL": "#EF4444"},
            template="plotly_dark",
        )
        fig_risk.update_layout(paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_risk, use_container_width=True)

    col_c, col_d = st.columns(2)
    with col_c:
        fig_exp = px.histogram(
            df,
            x="days_left",
            nbins=10,
            title="Expiry Date Analysis (Days Remaining)",
            color_discrete_sequence=["#10B981"],
            template="plotly_dark",
        )
        fig_exp.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_exp, use_container_width=True)

    with col_d:
        fig_sales = px.bar(
            df.sort_values("daily_sales", ascending=False).head(8),
            x="product_name",
            y="daily_sales",
            title="Top Products by Daily Sales Velocity",
            color_discrete_sequence=["#84CC16"],
            template="plotly_dark",
        )
        fig_sales.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_sales, use_container_width=True)

    # Critical Alerts & Recent AI Decisions
    st.subheader("🚨 Critical Alerts & Latest Recommendations")
    recs = generate_recommendations(df)
    if recs:
        st.dataframe(recs[:5], use_container_width=True)
    else:
        st.success("No critical waste alerts at this time.")
