"""
Shared LangGraph state definition for WasteWise AI Multi-Agent System.
"""

from typing import Any, Dict, List, TypedDict


class AgentState(TypedDict):
    run_id: str
    inventory_records: List[Dict[str, Any]]
    inventory_alerts: List[Dict[str, Any]]
    demand_forecasts: List[Dict[str, Any]]
    waste_risks: List[Dict[str, Any]]
    optimizations: List[Dict[str, Any]]
    final_decisions: List[Dict[str, Any]]
    execution_logs: List[Dict[str, Any]]
    errors: List[str]
    human_approval_required: bool
