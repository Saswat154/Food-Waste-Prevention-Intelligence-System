"""
Machine Learning Demand Forecasting page.
"""

import plotly.express as px
import streamlit as st
from services.forecasting_service import run_forecasting_pipeline
from services.inventory_service import get_inventory_df


def render():
    st.title("📈 ML Demand Forecasting")
    df = get_inventory_df()

    if df.empty:
        st.warning("No inventory data available for forecasting.")
        return

    horizon = st.slider("Forecast Horizon (Days)", min_value=3, max_value=14, value=7)
    if st.button("Run ML Demand Forecasting", type="primary"):
        with st.spinner("Training GradientBoostingRegressor with chronological split..."):
            result = run_forecasting_pipeline(df, horizon_days=horizon)
            st.session_state.forecast_result = result

    result = st.session_state.get("forecast_result")
    if result:
        st.info(result["message"])
        metrics = result.get("metrics", {})
        c1, c2, c3 = st.columns(3)
        c1.metric("Pipeline Mode", result["train_status"].upper())
        c2.metric("MAE", f"{metrics.get('mae', 'N/A')}")
        c3.metric("RMSE", f"{metrics.get('rmse', 'N/A')}")

        fdf = result["forecasts_df"]
        if not fdf.empty:
            selected_prod = st.selectbox("Select Product to Visualize", fdf["product_name"].unique().tolist())
            sub = fdf[fdf["product_name"] == selected_prod]
            fig = px.line(
                sub,
                x="forecast_date",
                y="predicted_demand",
                markers=True,
                title=f"{horizon}-Day Demand Forecast: {selected_prod}",
                template="plotly_dark",
            )
            fig.update_traces(line_color="#10B981")
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(fdf, use_container_width=True)
