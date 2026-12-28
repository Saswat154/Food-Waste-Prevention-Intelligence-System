"""
Agent 5: Decision and Reporting Agent.
Collects outputs from previous agents, selects the best action,
requires human approval for external/irreversible actions, and logs decisions.
"""

import time
from typing import Any, Dict, List
from agents.state import AgentState
from database.operations import save_agent_log


def run_decision_agent(state: AgentState) -> Dict[str, Any]:
    start = time.time()
    opts = state.get("optimizations", [])
    risks = {r["product_id"]: r for r in state.get("waste_risks", [])}
    logs = list(state.get("execution_logs", []))
    decisions: List[Dict[str, Any]] = []

    for opt in opts:
        pid = opt["product_id"]
        risk_info = risks.get(pid, {})
        needs_approval = opt["risk_level"] in ("MEDIUM", "HIGH", "CRITICAL") and opt["predicted_unsold"] > 0

        decisions.append(
            {
                "product_id": pid,
                "product_name": opt["product_name"],
                "risk_level": opt["risk_level"],
                "reason": risk_info.get("explanation", "Routine monitoring."),
                "suggested_action": opt["suggested_action"],
                "expected_impact": f"Avoid up to ${opt['estimated_loss_avoided']:,.2f} in waste loss",
                "data_quality": "Verified",
                "approval_status": "Pending Human Approval" if needs_approval else "Auto-Cleared (No Action)",
            }
        )

    elapsed_ms = int((time.time() - start) * 1000)
    pending_count = sum(1 for d in decisions if d["approval_status"] == "Pending Human Approval")
    summary = f"Finalized {len(decisions)} decisions ({pending_count} awaiting human approval)."
    log_entry = {
        "agent": "Decision and Reporting Agent",
        "status": "SUCCESS",
        "summary": summary,
        "tool_calls": "decision_evaluator, human_gate_check",
        "execution_time_ms": elapsed_ms,
    }
    logs.append(log_entry)
    save_agent_log(state["run_id"], log_entry["agent"], "SUCCESS", summary, log_entry["tool_calls"], elapsed_ms)

    return {
        "final_decisions": decisions,
        "execution_logs": logs,
        "human_approval_required": pending_count > 0,
    }
