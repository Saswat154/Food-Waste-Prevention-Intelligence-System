"""
AI Agent Center: Execute and inspect the 5-agent LangGraph multi-agent system.
"""

import streamlit as st
from agents.graph import execute_multi_agent_pipeline
from services.inventory_service import get_inventory_df


def render():
    st.title("🤖 AI Agent Center (LangGraph Multi-Agent)")
    st.markdown(
        "Orchestrates **5 specialized agents** via LangGraph shared state: "
        "`Inventory Monitoring` → `Demand Prediction` → `Waste Risk` → `Optimization` → `Decision & Reporting`."
    )

    df = get_inventory_df()
    if st.button("🚀 Execute Multi-Agent Pipeline", type="primary"):
        if df.empty:
            st.warning("No inventory records to process.")
            return
        with st.spinner("Running LangGraph 5-agent workflow..."):
            records = df.to_dict(orient="records")
            final_state = execute_multi_agent_pipeline(records)
            st.session_state.agent_state = final_state
            if "agent_history" not in st.session_state:
                st.session_state.agent_history = []
            st.session_state.agent_history.insert(0, final_state)

    state = st.session_state.get("agent_state")
    if state:
        st.success(f"Run `{state['run_id']}` completed. Human Approval Required: **{state['human_approval_required']}**")

        st.subheader("📋 Agent Execution Logs")
        st.dataframe(state.get("execution_logs", []), use_container_width=True)

        tab1, tab2, tab3 = st.tabs(["🚨 Inventory Alerts", "⚠️ Waste Risks", "✅ Final Decisions"])
        with tab1:
            st.dataframe(state.get("inventory_alerts", []), use_container_width=True)
        with tab2:
            st.dataframe(state.get("waste_risks", []), use_container_width=True)
        with tab3:
            st.dataframe(state.get("final_decisions", []), use_container_width=True)
