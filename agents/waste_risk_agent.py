"""
Agent 3: Food Waste Risk Agent.
Calculates expiry risk, compares stock with expected demand, and classifies risk.
"""

import time
from typing import Any, Dict, List
from agents.state import AgentState
from database.operations import save_agent_log
from utils.helpers import days_until_expiry


def classify_risk(days_left: int, unsold_qty: float, total_qty: float) -> str:
    """Deterministic risk classification into LOW, MEDIUM, HIGH, CRITICAL."""
    if days_left <= 0 or (days_left <= 1 and unsold_qty > 0):
        return "CRITICAL"
    unsold_ratio = (unsold_qty / total_qty) if total_qty > 0 else 0.0
    if days_left <= 2 and unsold_ratio >= 0.25:
        return "HIGH"
    if days_left <= 4 and unsold_ratio >= 0.15:
        return "MEDIUM"
    return "LOW"


def run_waste_risk_agent(state: AgentState) -> Dict[str, Any]:
    start = time.time()
    records = state.get("inventory_records", [])
    forecasts = {f["product_id"]: f["predicted_7d_demand"] for f in state.get("demand_forecasts", [])}
    logs = list(state.get("execution_logs", []))
    risks: List[Dict[str, Any]] = []

    for item in records:
        pid = item["product_id"]
        qty = float(item.get("quantity", 0))
        price = float(item.get("purchase_price", 0))
        days_left = days_until_expiry(item["expiry_date"])

        # Scale 7-day forecast to remaining shelf life
        pred_7d = float(forecasts.get(pid, float(item.get("daily_sales", 0)) * 7))
        daily_pred = pred_7d / 7.0
        expected_demand = round(daily_pred * max(0, days_left), 2)
        unsold_qty = round(max(0.0, qty - expected_demand), 2)
        est_loss = round(unsold_qty * price, 2)
        risk_level = classify_risk(days_left, unsold_qty, qty)

        risks.append(
            {
                "product_id": pid,
                "product_name": item["product_name"],
                "quantity": qty,
                "days_left": days_left,
                "expected_demand": expected_demand,
                "predicted_unsold": unsold_qty,
                "estimated_loss": est_loss,
                "risk_level": risk_level,
                "explanation": (
                    f"{qty} units in stock with {days_left} day(s) left; "
                    f"expected demand is {expected_demand} units, leaving {unsold_qty} unsold."
                ),
            }
        )

    elapsed_ms = int((time.time() - start) * 1000)
    high_crit = sum(1 for r in risks if r["risk_level"] in ("HIGH", "CRITICAL"))
    summary = f"Evaluated {len(risks)} products; identified {high_crit} HIGH/CRITICAL waste risks."
    log_entry = {
        "agent": "Food Waste Risk Agent",
        "status": "SUCCESS",
        "summary": summary,
        "tool_calls": "classify_risk, unsold_quantity_calculator",
        "execution_time_ms": elapsed_ms,
    }
    logs.append(log_entry)
    save_agent_log(state["run_id"], log_entry["agent"], "SUCCESS", summary, log_entry["tool_calls"], elapsed_ms)

    return {"waste_risks": risks, "execution_logs": logs}
