"""
Settings page: Environment status, Supabase connection check, and Gemini API status.
"""

import streamlit as st
from config import Config
from database.connection import check_connection, init_schema


def render():
    st.title("⚙️ Settings & System Health")

    st.subheader("🔑 API & Database Configuration")
    c1, c2 = st.columns(2)
    with c1:
        if Config.has_gemini_key():
            st.success(f"Gemini API Key: Configured (`{Config.GEMINI_MODEL}`)")
        else:
            st.warning("Gemini API Key: Not configured. Set `GEMINI_API_KEY` in `.env` or Render.")

    with c2:
        connected, msg = check_connection()
        if connected:
            st.success(msg)
        else:
            st.info(msg)

    if st.button("Initialize Supabase Schema"):
        ok, schema_msg = init_schema()
        if ok:
            st.success(schema_msg)
        else:
            st.warning(schema_msg)
