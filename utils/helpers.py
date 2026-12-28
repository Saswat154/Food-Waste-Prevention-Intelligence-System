"""
Helper functions for WasteWise AI.
"""

from datetime import date
import pandas as pd


def days_until_expiry(expiry_date: date, ref_date: date | None = None) -> int:
    """Return integer days remaining until expiry_date."""
    ref = ref_date or date.today()
    if isinstance(expiry_date, str):
        expiry_date = pd.to_datetime(expiry_date).date()
    return (expiry_date - ref).days


def format_currency(amount: float) -> str:
    """Format a float as USD currency."""
    return f"${amount:,.2f}"


def risk_badge_html(risk_level: str) -> str:
    """Return an HTML badge for a risk level."""
    lvl = (risk_level or "LOW").strip().upper()
    cls_map = {
        "LOW": "badge-low",
        "MEDIUM": "badge-medium",
        "HIGH": "badge-high",
        "CRITICAL": "badge-critical",
    }
    cls = cls_map.get(lvl, "badge-low")
    return f'<span class="badge {cls}">{lvl}</span>'
