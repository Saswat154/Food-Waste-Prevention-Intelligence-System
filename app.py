"""
WasteWise AI – Autonomous Food Waste Prevention & Inventory Intelligence System
Main Streamlit entry point.
"""

from pathlib import Path
import streamlit as st
from config import Config
from pages import (
    agent_center,
    assistant,
    donations,
    forecasting,
    inventory,
    knowledge_base,
    overview,
    recommendations,
    reports,
    settings,
    waste_analysis,
)

st.set_page_config(
    page_title="WasteWise AI | Food Waste Prevention",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Load custom CSS
css_path = Config.STYLES_DIR / "custom.css"
if css_path.exists():
    st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

PAGES = {
    "🏠 Home": "home",
    "📊 Overview Dashboard": overview,
    "📦 Inventory Management": inventory,
    "📈 Demand Forecasting": forecasting,
    "⚠️ Waste Risk Analysis": waste_analysis,
    "🤖 AI Agent Center": agent_center,
    "💡 Smart Recommendations": recommendations,
    "🤝 Food Donation Management": donations,
    "📚 RAG Knowledge Base": knowledge_base,
    "💬 AI Assistant": assistant,
    "📄 Analytics and Reports": reports,
    "⚙️ Settings": settings,
}

with st.sidebar:
    st.markdown(f"### 🌿 {Config.APP_NAME}")
    st.caption(Config.APP_TAGLINE)
    st.divider()
    selection = st.radio("Navigation", list(PAGES.keys()), label_visibility="collapsed")
    st.divider()
    st.caption(f"v{Config.APP_VERSION} • {Config.APP_ENV.title()}")


def render_landing_page():
    col1, col2 = st.columns([1.3, 1])
    with col1:
        st.markdown(
            """
            <div class="hero-container">
                <div class="hero-badge">AUTONOMOUS FOOD INTELLIGENCE</div>
                <div class="hero-title">WasteWise AI</div>
                <p class="hero-subtitle">
                    <strong>Think Smarter. Waste Less. Sustain More.</strong><br><br>
                    An autonomous food waste prevention &amp; inventory intelligence platform combining
                    <strong>LangGraph Multi-Agent Systems</strong>, <strong>Machine Learning Demand Forecasting</strong>,
                    and <strong>Gemini RAG</strong> to help supermarkets, restaurants, and warehouses cut waste.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("🚀 Launch Overview Dashboard", type="primary"):
            st.info("Select **📊 Overview Dashboard** from the sidebar to begin.")

    with col2:
        hero_img = Config.IMAGES_DIR / "hero_sustainability.jpg"
        if hero_img.exists():
            st.image(str(hero_img), use_container_width=True)

    st.markdown(
        '<div class="app-footer">WasteWise AI • Built with Python, Streamlit, LangGraph, Scikit-Learn, ChromaDB &amp; Google Gemini</div>',
        unsafe_allow_html=True,
    )


if selection == "🏠 Home":
    render_landing_page()
else:
    PAGES[selection].render()
