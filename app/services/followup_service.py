from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from agent.graph import compile_graph
from agent.state import CDFState, MODEL_NAME, PROMPT_VERSION, new_message, now_iso


_graph = compile_graph()


def _reset_trace_metrics(state: CDFState) -> None:
    """Clear per-request trace fields; preserved keys under metrics may be overwritten by nodes."""
    m = dict(state.get("metrics") or {})
    m["route_path"] = []
    m["node_timings_ms"] = {}
    state["metrics"] = m


def _set_audit_fields(state: CDFState, *, session_id: str, request_id: str) -> None:
    state["session_id"] = session_id
    state["request_id"] = request_id
    state["updated_at"] = now_iso()
    state["model_name"] = MODEL_NAME
    state["prompt_version"] = PROMPT_VERSION


def run_user_message(state: CDFState, *, session_id: str, message: str) -> CDFState:
    request_id = str(uuid.uuid4())
    _set_audit_fields(state, session_id=session_id, request_id=request_id)

    # 新一轮患者输入：清理上一轮 HITL 决策，避免误入 human_review 分支
    state.pop("review_decision", None)

    msgs = state.get("messages", [])
    state["messages"] = msgs + [new_message(role="user", content=message)]

    _reset_trace_metrics(state)
    # run graph to completion / stable point (END)
    updated: CDFState = _graph.invoke(state)  # type: ignore[assignment]
    _set_audit_fields(updated, session_id=session_id, request_id=request_id)
    return updated


def apply_human_review(
    state: CDFState,
    *,
    session_id: str,
    action: str,
    actor_role: str,
    comment: str | None,
) -> CDFState:
    request_id = str(uuid.uuid4())
    _set_audit_fields(state, session_id=session_id, request_id=request_id)

    state["review_decision"] = {
        "action": action,
        "actor_role": actor_role,
        "comment": comment or "",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    msgs = state.get("messages", [])
    state["messages"] = msgs + [
        new_message(
            role="doctor" if actor_role == "doctor" else "admin",
            content=f"[HUMAN_REVIEW] action={action} comment={(comment or '').strip()}",
            meta={"action": action},
        )
    ]

    _reset_trace_metrics(state)
    updated: CDFState = _graph.invoke(state)  # type: ignore[assignment]
    _set_audit_fields(updated, session_id=session_id, request_id=request_id)
    return updated

