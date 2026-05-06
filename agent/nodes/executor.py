from __future__ import annotations

from agent.state import CDFState


def executor_node(state: CDFState) -> CDFState:
    """Stage A placeholder: summarize today's tasks / adherence stub."""
    plan = state.get("followup_plan", {})
    tasks = plan.get("tasks", [])
    state["adherence"] = {
        "today_tasks": tasks[:2],
        "checkins": [],
    }
    return state

