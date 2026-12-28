"""
Agent 4: Optimization Agent.
Uses deterministic Python calculations to suggest discounts, stock adjustments,
and donation opportunities with estimated financial impact.
"""

import time
from typing import Any, Dict, List
from agents.state import AgentState
from database.operations import save_agent_log


def run_optimization_agent(state: AgentState) -> Dict[str, Any]:
    start = time.time()
    risks = state.get("waste_risks", [])
    logs = list(state.get("execution_logs", []))
    optimizations: List[Dict[str, Any]] = []

    for r in risks:
        unsold = float(r["predicted_unsold"])
        days_left = int(r["days_left"])
        loss = float(r["estimated_loss"])
        risk_level = r["risk_level"]

        if unsold <= 0 and risk_level == "LOW":
            action = "Maintain current pricing and stock."
            discount_pct = 0
            donate_qty = 0.0
            recoverable = 0.0
        elif risk_level == "CRITICAL" and days_left >= 1:
            discount_pct = 40
            donate_qty = round(unsold * 0.5, 2)
            action = f"Review 40% markdown and prepare {donate_qty} units for verified food donation."
            recoverable = round(loss * 0.55, 2)
        elif risk_level == "HIGH":
            discount_pct = 25
            donate_qty = round(unsold * 0.3, 2)
            action = f"Review 25% promotional discount; flag {donate_qty} units for potential donation."
            recoverable = round(loss * 0.65, 2)
        else:
            discount_pct = 15
            donate_qty = 0.0
            action = "Review 15% bundle/loyalty promotion and reduce next reorder."
            recoverable = round(loss * 0.5, 2)

        optimizations.append(
            {
                "product_id": r["product_id"],
                "product_name": r["product_name"],
                "risk_level": risk_level,
                "predicted_unsold": unsold,
                "suggested_discount_pct": discount_pct,
                "suggested_donation_qty": donate_qty,
                "suggested_action": action,
                "estimated_loss_avoided": recoverable,
            }
        )

    elapsed_ms = int((time.time() - start) * 1000)
    total_saved = sum(o["estimated_loss_avoided"] for o in optimizations)
    summary = f"Computed deterministic optimizations for {len(optimizations)} items; potential recovery ${total_saved:,.2f}."
    log_entry = {
        "agent": "Optimization Agent",
        "status": "SUCCESS",
        "summary": summary,
        "tool_calls": "deterministic_discount_optimizer, donation_allocator",
        "execution_time_ms": elapsed_ms,
    }
    logs.append(log_entry)
    save_agent_log(state["run_id"], log_entry["agent"], "SUCCESS", summary, log_entry["tool_calls"], elapsed_ms)

    return {"optimizations": optimizations, "execution_logs": logs}
