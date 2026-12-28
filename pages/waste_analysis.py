"""
Waste Risk Analysis page.
"""

import plotly.express as px
import streamlit as st
from agents.waste_risk_agent import classify_risk
from services.inventory_service import get_inventory_df


def render():
    st.title("⚠️ Waste Risk Analysis")
    df = get_inventory_df()
    if df.empty:
        st.warning("No inventory data available.")
        return

    df["risk_level"] = df.apply(
        lambda r: classify_risk(int(r["days_left"]), float(r["predicted_unsold"]), float(r["quantity"])),
        axis=1,
    )

    fig = px.scatter(
        df,
        x="days_left",
        y="estimated_loss",
        size="quantity",
        color="risk_level",
        hover_name="product_name",
        title="Waste Risk Matrix: Days Left vs. Estimated Financial Loss",
        color_discrete_map={"LOW": "#10B981", "MEDIUM": "#F59E0B", "HIGH": "#F97316", "CRITICAL": "#EF4444"},
        template="plotly_dark",
    )
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Detailed Risk Breakdown")
    cols = ["product_id", "product_name", "category", "quantity", "days_left", "predicted_unsold", "estimated_loss", "risk_level"]
    st.dataframe(df[cols].sort_values("estimated_loss", ascending=False), use_container_width=True)
