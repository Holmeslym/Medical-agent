from __future__ import annotations

import re
from typing import Any

from agent.state import CDFState, new_message


_BP_RE = re.compile(
    r"(?:血压)?\s*[:：]?\s*(?:收缩压|SBP|systolic)?\s*([1-2]\d{2})\s*(?:/|\\|／)\s*(?:舒张压|DBP|diastolic)?\s*((?:[4-9]\d)|(?:1\d{2}))",
    re.IGNORECASE,
)


def _extract_bp(text: str) -> dict[str, Any] | None:
    m = _BP_RE.search(text)
    if not m:
        return None
    sbp = int(m.group(1))
    dbp = int(m.group(2))
    return {"sbp": sbp, "dbp": dbp, "unit": "mmHg"}


def intake_node(state: CDFState) -> CDFState:
    """Collect/normalize minimal inputs. Stage A: parse BP from user messages."""
    messages = state.get("messages", [])
    last_user = next((m for m in reversed(messages) if m["role"] == "user"), None)
    if last_user:
        bp = _extract_bp(last_user["content"])
        if bp:
            vitals = dict(state.get("vitals", {}))
            vitals["blood_pressure"] = bp
            state["vitals"] = vitals

    vitals = state.get("vitals", {})
    bp = vitals.get("blood_pressure")
    if not bp:
        assistant = (
            "为了进行随访辅助，请先补充本次关键指标（例如血压：收缩压/舒张压，单位 mmHg）。"
            "（提示：本系统为 AI 辅助，非诊断非处方，需人工审核）"
        )
        state["assistant_message"] = assistant
        state["next_action"] = "NEED_MORE_INFO"
        state["messages"] = messages + [new_message(role="assistant", content=assistant)]
        return state

    state["next_action"] = "CONTINUE"
    return state

