"""
LangGraph Multi-Agent Orchestration Graph for WasteWise AI.
"""

import uuid
from typing import Any, Dict, List
from langgraph.graph import END, StateGraph
from agents.decision_agent import run_decision_agent
from agents.demand_agent import run_demand_agent
from agents.inventory_agent import run_inventory_agent
from agents.optimization_agent import run_optimization_agent
from agents.state import AgentState
from agents.waste_risk_agent import run_waste_risk_agent


def build_wastewise_graph():
    """Construct and compile the 5-agent LangGraph workflow."""
    workflow = StateGraph(AgentState)

    workflow.add_node("inventory_agent", run_inventory_agent)
    workflow.add_node("demand_agent", run_demand_agent)
    workflow.add_node("waste_risk_agent", run_waste_risk_agent)
    workflow.add_node("optimization_agent", run_optimization_agent)
    workflow.add_node("decision_agent", run_decision_agent)

    workflow.set_entry_point("inventory_agent")
    workflow.add_edge("inventory_agent", "demand_agent")
    workflow.add_edge("demand_agent", "waste_risk_agent")
    workflow.add_edge("waste_risk_agent", "optimization_agent")
    workflow.add_edge("optimization_agent", "decision_agent")
    workflow.add_edge("decision_agent", END)

    return workflow.compile()


def execute_multi_agent_pipeline(inventory_records: List[Dict[str, Any]]) -> AgentState:
    """Execute the full 5-agent LangGraph pipeline and return the final state."""
    graph = build_wastewise_graph()
    initial_state: AgentState = {
        "run_id": str(uuid.uuid4())[:8],
        "inventory_records": inventory_records,
        "inventory_alerts": [],
        "demand_forecasts": [],
        "waste_risks": [],
        "optimizations": [],
        "final_decisions": [],
        "execution_logs": [],
        "errors": [],
        "human_approval_required": False,
    }
    return graph.invoke(initial_state)
