"""
Agent 1: Inventory Monitoring Agent.
Reads inventory data, checks expiry dates, detects excess stock and inconsistent records.
"""

import time
from typing import Any, Dict, List
from agents.state import AgentState
from database.operations import save_agent_log
from utils.helpers import days_until_expiry


def run_inventory_agent(state: AgentState) -> Dict[str, Any]:
    start = time.time()
    records = state.get("inventory_records", [])
    alerts: List[Dict[str, Any]] = []
    logs = list(state.get("execution_logs", []))

    for item in records:
        days_left = days_until_expiry(item["expiry_date"])
        qty = float(item.get("quantity", 0))
        daily_sales = float(item.get("daily_sales", 0))

        if days_left <= 2:
            alerts.append(
                {
                    "product_id": item["product_id"],
                    "product_name": item["product_name"],
                    "alert_type": "NEAR_EXPIRY",
                    "days_left": days_left,
                    "detail": f"Expires in {days_left} day(s).",
                }
            )
        if daily_sales > 0 and qty > daily_sales * 14:
            alerts.append(
                {
                    "product_id": item["product_id"],
                    "product_name": item["product_name"],
                    "alert_type": "EXCESS_STOCK",
                    "days_left": days_left,
                    "detail": f"Stock ({qty}) exceeds 14 days of average sales ({daily_sales}/day).",
                }
            )
        if float(item.get("selling_price", 0)) < float(item.get("purchase_price", 0)):
            alerts.append(
                {
                    "product_id": item["product_id"],
                    "product_name": item["product_name"],
                    "alert_type": "INCONSISTENT_PRICING",
                    "days_left": days_left,
                    "detail": "Selling price is lower than purchase price.",
                }
            )

    elapsed_ms = int((time.time() - start) * 1000)
    summary = f"Scanned {len(records)} products; detected {len(alerts)} inventory alerts."
    log_entry = {
        "agent": "Inventory Monitoring Agent",
        "status": "SUCCESS",
        "summary": summary,
        "tool_calls": "days_until_expiry, stock_threshold_check",
        "execution_time_ms": elapsed_ms,
    }
    logs.append(log_entry)
    save_agent_log(state["run_id"], log_entry["agent"], "SUCCESS", summary, log_entry["tool_calls"], elapsed_ms)

    return {"inventory_alerts": alerts, "execution_logs": logs}
