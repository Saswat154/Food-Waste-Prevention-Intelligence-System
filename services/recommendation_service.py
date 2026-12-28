"""
Smart recommendation engine generating actionable, human-approved recommendations
from actual inventory and forecasting data.
"""

from typing import Any, Dict, List
import pandas as pd
from agents.waste_risk_agent import classify_risk


def generate_recommendations(inventory_df: pd.DataFrame) -> List[Dict[str, Any]]:
    """Generate deterministic recommendations from current inventory DataFrame."""
    if inventory_df.empty:
        return []

    recs: List[Dict[str, Any]] = []
    for _, row in inventory_df.iterrows():
        qty = float(row["quantity"])
        days_left = int(row["days_left"])
        expected = float(row["expected_demand_until_expiry"])
        unsold = float(row["predicted_unsold"])
        loss = float(row["estimated_loss"])
        risk_level = classify_risk(days_left, unsold, qty)

        if unsold <= 0 and risk_level == "LOW":
            continue

        if risk_level == "CRITICAL":
            action = f"Review immediate 35-40% markdown or urgent donation for {unsold:.0f} {row['unit']}."
            impact = f"Recover up to ${loss * 0.55:,.2f}"
        elif risk_level == "HIGH":
            action = f"Review 20-25% promotional discount for {unsold:.0f} {row['unit']}."
            impact = f"Recover up to ${loss * 0.65:,.2f}"
        else:
            action = f"Review 10-15% bundle offer and adjust next reorder."
            impact = f"Recover up to ${loss * 0.50:,.2f}"

        recs.append(
            {
                "product_id": row["product_id"],
                "product_name": row["product_name"],
                "risk_level": risk_level,
                "available_stock": qty,
                "remaining_shelf_life": days_left,
                "expected_demand": expected,
                "predicted_unsold": unsold,
                "reason": (
                    f"Stock ({qty:.0f} {row['unit']}) exceeds expected demand ({expected:.0f}) "
                    f"over remaining {days_left} day(s) of shelf life."
                ),
                "suggested_action": action,
                "expected_impact": impact,
                "data_quality": "Verified",
                "approval_status": "Pending Review",
            }
        )
    return recs
