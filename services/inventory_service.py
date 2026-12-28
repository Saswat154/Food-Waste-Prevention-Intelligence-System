"""
Inventory service layer managing inventory state, CRUD, CSV import/export, and KPIs.
"""

from typing import Any, Dict, List, Tuple
import pandas as pd
import streamlit as st
from database.operations import (
    delete_product_db,
    fetch_all_products,
    get_demo_inventory,
    upsert_product,
)
from utils.helpers import days_until_expiry
from utils.validators import validate_inventory_csv, validate_product_record


def init_inventory_state() -> None:
    """Initialize inventory in session_state from DB or Demo Data."""
    if "inventory_df" not in st.session_state:
        db_df = fetch_all_products()
        if db_df is not None and not db_df.empty:
            st.session_state.inventory_df = db_df
            st.session_state.is_demo_data = False
        else:
            st.session_state.inventory_df = pd.DataFrame(get_demo_inventory())
            st.session_state.is_demo_data = True


def get_inventory_df() -> pd.DataFrame:
    """Return the current inventory DataFrame with computed helper columns."""
    init_inventory_state()
    df = st.session_state.inventory_df.copy()
    if df.empty:
        return df

    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(0.0)
    df["purchase_price"] = pd.to_numeric(df["purchase_price"], errors="coerce").fillna(0.0)
    df["selling_price"] = pd.to_numeric(df["selling_price"], errors="coerce").fillna(0.0)
    df["daily_sales"] = pd.to_numeric(df["daily_sales"], errors="coerce").fillna(0.0)
    df["days_left"] = df["expiry_date"].apply(days_until_expiry)
    df["inventory_value"] = df["quantity"] * df["purchase_price"]
    df["expected_demand_until_expiry"] = (df["daily_sales"] * df["days_left"].clip(lower=0)).round(2)
    df["predicted_unsold"] = (df["quantity"] - df["expected_demand_until_expiry"]).clip(lower=0).round(2)
    df["estimated_loss"] = (df["predicted_unsold"] * df["purchase_price"]).round(2)
    return df


def add_or_update_product(record: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Validate and add/update a product in both session_state and DB (if connected)."""
    is_valid, errors = validate_product_record(record)
    if not is_valid:
        return False, errors

    init_inventory_state()
    df = st.session_state.inventory_df.copy()
    pid = str(record["product_id"]).strip()

    if pid in df["product_id"].astype(str).values:
        df = df[df["product_id"].astype(str) != pid]

    new_row = pd.DataFrame([record])
    st.session_state.inventory_df = pd.concat([df, new_row], ignore_index=True)
    st.session_state.is_demo_data = False
    upsert_product(record)
    return True, []


def delete_product(product_id: str) -> bool:
    """Delete a product by ID."""
    init_inventory_state()
    df = st.session_state.inventory_df.copy()
    st.session_state.inventory_df = df[df["product_id"].astype(str) != str(product_id)]
    delete_product_db(product_id)
    return True


def import_inventory_csv(uploaded_file) -> Tuple[bool, List[str], int]:
    """Validate and import an uploaded CSV file into inventory."""
    try:
        df = pd.read_csv(uploaded_file)
    except Exception as exc:
        return False, [f"Failed to parse CSV: {exc}"], 0

    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    is_valid, errors = validate_inventory_csv(df)
    if not is_valid:
        return False, errors, 0

    valid_rows = []
    row_errors = []
    for idx, row in df.iterrows():
        rec = row.to_dict()
        ok, errs = validate_product_record(rec)
        if ok:
            valid_rows.append(rec)
            upsert_product(rec)
        else:
            row_errors.append(f"Row {idx + 1}: {'; '.join(errs)}")

    if not valid_rows:
        return False, row_errors or ["No valid rows found."], 0

    st.session_state.inventory_df = pd.DataFrame(valid_rows)
    st.session_state.is_demo_data = False
    return True, row_errors, len(valid_rows)
