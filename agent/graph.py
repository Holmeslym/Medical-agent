from __future__ import annotations

import time
from collections.abc import Callable
from typing import Literal

from langgraph.graph import END, StateGraph

from agent.nodes.executor import executor_node
from agent.nodes.human_review import human_review_node
from agent.nodes.intake import intake_node
from agent.nodes.planner import planner_node
from agent.nodes.reporter import reporter_node
from agent.nodes.risk import risk_node
from agent.state import CDFState


NodeName = Literal["Intake", "Planner", "Executor", "Risk", "Reporter", "HumanReview"]


def _timed_node(
    name: str, fn: Callable[[CDFState], CDFState]
) -> Callable[[CDFState], CDFState]:
    """Record per-node wall time and append to metrics.route_path (Stage D observability)."""

    def inner(state: CDFState) -> CDFState:
        t0 = time.perf_counter()
        out = fn(state)
        dt_ms = round((time.perf_counter() - t0) * 1000.0, 3)
        metrics = dict(out.get("metrics") or {})
        nm = dict(metrics.get("node_timings_ms") or {})
        nm[name] = dt_ms
        metrics["node_timings_ms"] = nm
        rp = list(metrics.get("route_path") or [])
        rp.append(name)
        metrics["route_path"] = rp
        out["metrics"] = metrics
        return out

    return inner


def build_graph() -> StateGraph:
    graph = StateGraph(CDFState)

    graph.add_node("Intake", _timed_node("Intake", intake_node))
    graph.add_node("Planner", _timed_node("Planner", planner_node))
    graph.add_node("Executor", _timed_node("Executor", executor_node))
    graph.add_node("Risk", _timed_node("Risk", risk_node))
    graph.add_node("Reporter", _timed_node("Reporter", reporter_node))
    graph.add_node("HumanReview", _timed_node("HumanReview", human_review_node))

    graph.set_entry_point("Intake")

    def route_after_intake(state: CDFState) -> NodeName | str:
        if state.get("next_action") == "NEED_MORE_INFO":
            return END
        return "Planner"

    graph.add_conditional_edges("Intake", route_after_intake)
    graph.add_edge("Planner", "Executor")
    graph.add_edge("Executor", "Risk")
    graph.add_edge("Risk", "Reporter")

    def route_after_reporter(state: CDFState) -> NodeName | str:
        if state.get("next_action") == "HUMAN_REVIEW":
            return "HumanReview"
        return END

    graph.add_conditional_edges("Reporter", route_after_reporter)

    def route_after_human_review(state: CDFState) -> NodeName | str:
        action = state.get("next_action")
        if action == "REPLAN":
            return "Planner"
        if action == "NEED_MORE_INFO":
            return "Intake"
        return END

    graph.add_conditional_edges("HumanReview", route_after_human_review)
    return graph


def compile_graph():
    return build_graph().compile()

