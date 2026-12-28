from agents.graph import execute_multi_agent_pipeline
from database.operations import get_demo_inventory


def test_multi_agent_pipeline_executes():
    records = get_demo_inventory()
    state = execute_multi_agent_pipeline(records)
    assert len(state["execution_logs"]) == 5
    assert len(state["waste_risks"]) == len(records)
    assert len(state["final_decisions"]) == len(records)
    assert state["errors"] == []
