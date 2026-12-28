"""
Inventory Management page: CRUD, search, filter, CSV upload & export.
"""

from datetime import date, timedelta
import streamlit as st
from services.inventory_service import (
    add_or_update_product,
    delete_product,
    get_inventory_df,
    import_inventory_csv,
)


def render():
    st.title("📦 Inventory Management")
    df = get_inventory_df()

    # Search & Filter
    c1, c2, c3 = st.columns([2, 1, 1])
    search_q = c1.text_input("Search by Product Name or ID", "")
    categories = ["All"] + sorted(df["category"].dropna().unique().tolist()) if not df.empty else ["All"]
    selected_cat = c2.selectbox("Filter by Category", categories)
    expiry_filter = c3.selectbox("Filter by Expiry", ["All", "Expiring ≤ 2 days", "Expiring ≤ 5 days", "Expired"])

    filtered = df.copy()
    if search_q:
        mask = (
            filtered["product_name"].str.contains(search_q, case=False, na=False)
            | filtered["product_id"].str.contains(search_q, case=False, na=False)
        )
        filtered = filtered[mask]
    if selected_cat != "All":
        filtered = filtered[filtered["category"] == selected_cat]
    if expiry_filter == "Expiring ≤ 2 days":
        filtered = filtered[filtered["days_left"] <= 2]
    elif expiry_filter == "Expiring ≤ 5 days":
        filtered = filtered[filtered["days_left"] <= 5]
    elif expiry_filter == "Expired":
        filtered = filtered[filtered["days_left"] < 0]

    st.dataframe(filtered, use_container_width=True)

    # CSV Export
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Export Inventory CSV", data=csv_bytes, file_name="wastewise_inventory.csv", mime="text/csv")

    st.divider()
    tab_add, tab_csv, tab_del = st.tabs(["➕ Add / Update Product", "📤 Upload CSV", "🗑️ Delete Product"])

    with tab_add:
        with st.form("product_form"):
            col1, col2, col3 = st.columns(3)
            pid = col1.text_input("Product ID*", placeholder="WW-109")
            pname = col2.text_input("Product Name*", placeholder="Organic Strawberries")
            cat = col3.selectbox("Category*", ["Produce", "Dairy", "Bakery", "Meat & Poultry", "Seafood", "Beverages", "Other"])

            col4, col5, col6 = st.columns(3)
            qty = col4.number_input("Quantity*", min_value=0.0, value=50.0)
            unit = col5.text_input("Unit*", value="packs")
            daily_sales = col6.number_input("Daily Sales*", min_value=0.0, value=10.0)

            col7, col8, col9 = st.columns(3)
            p_price = col7.number_input("Purchase Price ($)*", min_value=0.0, value=2.0)
            s_price = col8.number_input("Selling Price ($)*", min_value=0.0, value=4.0)
            storage = col9.selectbox("Storage Type", ["Refrigerated", "Frozen", "Ambient"])

            col10, col11, col12 = st.columns(3)
            p_date = col10.date_input("Purchase Date", value=date.today())
            e_date = col11.date_input("Expiry Date", value=date.today() + timedelta(days=5))
            supplier = col12.text_input("Supplier", value="Local Farm Co.")

            if st.form_submit_button("Save Product"):
                rec = {
                    "product_id": pid.strip(),
                    "product_name": pname.strip(),
                    "category": cat,
                    "quantity": qty,
                    "unit": unit.strip(),
                    "purchase_price": p_price,
                    "selling_price": s_price,
                    "purchase_date": p_date.isoformat(),
                    "expiry_date": e_date.isoformat(),
                    "daily_sales": daily_sales,
                    "supplier": supplier.strip(),
                    "storage_type": storage,
                }
                ok, errs = add_or_update_product(rec)
                if ok:
                    st.success(f"Saved {pname} ({pid}).")
                    st.rerun()
                else:
                    for e in errs:
                        st.error(e)

    with tab_csv:
        uploaded = st.file_uploader("Upload Inventory CSV", type=["csv"])
        if uploaded and st.button("Import CSV"):
            ok, errs, count = import_inventory_csv(uploaded)
            if ok:
                st.success(f"Imported {count} valid products.")
                if errs:
                    st.warning("Some rows were skipped:\n" + "\n".join(errs[:5]))
                st.rerun()
            else:
                for e in errs:
                    st.error(e)

    with tab_del:
        if not df.empty:
            del_id = st.selectbox("Select Product ID to Delete", df["product_id"].tolist())
            if st.button("Delete Selected Product", type="primary"):
                delete_product(del_id)
                st.success(f"Deleted {del_id}.")
                st.rerun()
