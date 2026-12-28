"""
Food Donation Management page with eligibility policies and human verification.
"""

import streamlit as st
from services.inventory_service import get_inventory_df


def render():
    st.title("🤝 Food Donation Management")
    st.info("Human verification is required before confirming any food donation. Expired or unsafe items are excluded.")

    df = get_inventory_df()
    eligible = df[(df["days_left"] >= 1) & (df["predicted_unsold"] > 0)].copy()

    st.subheader("Eligible Surplus Products (Remaining Shelf Life ≥ 1 Day)")
    if eligible.empty:
        st.write("No surplus products currently eligible for donation.")
    else:
        st.dataframe(
            eligible[["product_id", "product_name", "category", "predicted_unsold", "unit", "days_left", "storage_type"]],
            use_container_width=True,
        )

    if "donation_records" not in st.session_state:
        st.session_state.donation_records = []

    st.subheader("📝 Log Verified Donation")
    with st.form("donation_form"):
        c1, c2 = st.columns(2)
        prod_names = eligible["product_name"].tolist() if not eligible.empty else ["No Eligible Items"]
        selected_prod = c1.selectbox("Product", prod_names)
        qty = c2.number_input("Quantity to Donate", min_value=1.0, value=10.0)

        c3, c4 = st.columns(2)
        org_name = c3.text_input("Recipient Organization*", placeholder="City Food Bank")
        org_contact = c4.text_input("Organization Contact", placeholder="donations@cityfoodbank.org")
        verified = st.checkbox("I verify this food meets safety and storage guidelines for donation.")

        if st.form_submit_button("Record Donation"):
            if not org_name.strip():
                st.error("Recipient Organization is required.")
            elif not verified:
                st.error("Human safety verification is required.")
            else:
                st.session_state.donation_records.append(
                    {
                        "product_name": selected_prod,
                        "quantity": qty,
                        "organization": org_name.strip(),
                        "contact": org_contact.strip(),
                        "status": "Verified & Scheduled",
                    }
                )
                st.success(f"Donation of {qty} {selected_prod} to {org_name} recorded.")

    if st.session_state.donation_records:
        st.subheader("📜 Donation History")
        st.dataframe(st.session_state.donation_records, use_container_width=True)
