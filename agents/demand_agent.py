"""
Agent 2: Demand Prediction Agent.
Accesses ML forecasting tools to predict future demand for each product.
"""

import time
from typing import Any, Dict, List
import pandas as pd
from agents.state import AgentState
from database.operations import save_agent_log
from services.forecasting_service import run_forecasting_pipeline


def run_demand_agent(state: AgentState) -> Dict[str, Any]:
    start = time.time()
    records = state.get("inventory_records", [])
    logs = list(state.get("execution_logs", []))
    errors = list(state.get("errors", []))

    if not records:
        logs.append(
            {
                "agent": "Demand Prediction Agent",
                "status": "SKIPPED",
                "summary": "No inventory records available.",
                "tool_calls": "none",
                "execution_time_ms": 0,
            }
        )
        return {"demand_forecasts": [], "execution_logs": logs}

    try:
        inv_df = pd.DataFrame(records)
        pipeline_out = run_forecasting_pipeline(inv_df, horizon_days=7)
        forecasts_df = pipeline_out["forecasts_df"]

        # Aggregate 7-day expected demand per product
        agg = (
            forecasts_df.groupby(["product_id", "product_name", "model_used"], as_index=False)["predicted_demand"]
            .sum()
            .rename(columns={"predicted_demand": "predicted_7d_demand"})
        )
        demand_list: List[Dict[str, Any]] = agg.to_dict(orient="records")
        summary = f"Generated 7-day demand forecasts for {len(demand_list)} products ({pipeline_out['train_status']})."
        status = "SUCCESS"
    except Exception as exc:
        demand_list = []
        summary = f"Demand forecasting failed: {exc}"
        status = "ERROR"
        errors.append(summary)

    elapsed_ms = int((time.time() - start) * 1000)
    log_entry = {
        "agent": "Demand Prediction Agent",
        "status": status,
        "summary": summary,
        "tool_calls": "run_forecasting_pipeline, predict_product_demand",
        "execution_time_ms": elapsed_ms,
    }
    logs.append(log_entry)
    save_agent_log(state["run_id"], log_entry["agent"], status, summary, log_entry["tool_calls"], elapsed_ms)

    return {"demand_forecasts": demand_list, "execution_logs": logs, "errors": errors}
