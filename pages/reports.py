"""
Analytics and Reports page with PDF (ReportLab) and CSV downloads.
"""

import streamlit as st
from services.inventory_service import get_inventory_df
from services.recommendation_service import generate_recommendations
from services.report_service import generate_pdf_report


def render():
    st.title("📄 Analytics & Reports")
    df = get_inventory_df()
    if df.empty:
        st.warning("No inventory data available for reporting.")
        return

    report_type = st.selectbox(
        "Select Report Type",
        [
            "Daily Inventory Report",
            "Weekly Waste Analysis",
            "AI Recommendation Report",
        ],
    )

    if report_type == "AI Recommendation Report":
        import pandas as pd
        recs = generate_recommendations(df)
        report_df = pd.DataFrame(recs)
        summary = [f"Total Recommendations: {len(report_df)}"]
    else:
        report_df = df[["product_id", "product_name", "category", "quantity", "days_left", "predicted_unsold", "estimated_loss"]]
        summary = [
            f"Total Products: {len(df)}",
            f"Total Inventory Value: ${df['inventory_value'].sum():,.2f}",
            f"Estimated Financial Loss at Risk: ${df['estimated_loss'].sum():,.2f}",
        ]

    st.dataframe(report_df, use_container_width=True)

    c1, c2 = st.columns(2)
    csv_data = report_df.to_csv(index=False).encode("utf-8")
    c1.download_button("⬇️ Download CSV", data=csv_data, file_name=f"{report_type.lower().replace(' ', '_')}.csv", mime="text/csv")

    pdf_bytes = generate_pdf_report(report_type, summary, report_df)
    c2.download_button("⬇️ Download PDF (ReportLab)", data=pdf_bytes, file_name=f"{report_type.lower().replace(' ', '_')}.pdf", mime="application/pdf")
