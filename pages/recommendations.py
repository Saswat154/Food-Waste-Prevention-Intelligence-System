"""
Smart Recommendations page with human-in-the-loop approval.
"""

import streamlit as st
from services.inventory_service import get_inventory_df
from services.recommendation_service import generate_recommendations


def render():
    st.title("💡 Smart Recommendations")
    df = get_inventory_df()
    recs = generate_recommendations(df)

    if not recs:
        st.success("All inventory items are healthy. No urgent recommendations.")
        return

    if "approved_recs" not in st.session_state:
        st.session_state.approved_recs = {}

    for rec in recs:
        pid = rec["product_id"]
        status = st.session_state.approved_recs.get(pid, rec["approval_status"])
        with st.expander(f"[{rec['risk_level']}] {rec['product_name']} — {status}", expanded=True):
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Available Stock", f"{rec['available_stock']:.0f}")
            c2.metric("Shelf Life Left", f"{rec['remaining_shelf_life']} days")
            c3.metric("Expected Demand", f"{rec['expected_demand']:.0f}")
            c4.metric("Predicted Unsold", f"{rec['predicted_unsold']:.0f}")

            st.write(f"**Reason:** {rec['reason']}")
            st.write(f"**Suggested Action:** {rec['suggested_action']}")
            st.write(f"**Expected Impact:** {rec['expected_impact']} | **Data Quality:** {rec['data_quality']}")

            b1, b2, _ = st.columns([1, 1, 4])
            if b1.button("✅ Approve", key=f"app_{pid}"):
                st.session_state.approved_recs[pid] = "Approved by Human"
                st.rerun()
            if b2.button("❌ Dismiss", key=f"dis_{pid}"):
                st.session_state.approved_recs[pid] = "Dismissed"
                st.rerun()
