from __future__ import annotations

from agent.safety.output_checker import sanitize_assistant_output
from agent.state import CDFState, new_message


def reporter_node(state: CDFState) -> CDFState:
    """Generate user-facing assistant message (no diagnosis/prescription)."""
    plan = state.get("followup_plan", {})
    tasks = plan.get("tasks", [])
    risk = state.get("risk_flags", {})

    lines: list[str] = []
    lines.append("随访助手（演示版）给出的下一步建议如下（AI 辅助，需人工审核；不诊断不处方）：")
    lines.append("")

    if tasks:
        lines.append("1) 今日/近期建议：")
        for t in tasks[:5]:
            item = t.get("item", "")
            freq = t.get("frequency", "")
            note = t.get("note", "")
            lines.append(f"- {item}（{freq}）{('：' + note) if note else ''}")
        lines.append("")

    level = risk.get("level", "unknown")
    reasons = risk.get("reasons", [])
    ne = risk.get("narrative_explanation")
    if ne:
        lines.append("2) 风险说明（非诊断）：")
        lines.append(ne)
        lines.append("")
    elif reasons:
        lines.append(f"2) 风险提示：{level}")
        for r in reasons[:5]:
            lines.append(f"- {r}")
        lines.append("")

    if risk.get("high_risk"):
        lines.append(
            "重要提示：当前指标提示可能需要尽快由医生评估（非诊断结论）。"
            "本系统已触发人工审核（HITL）；在医生确认前，请勿仅依据本输出自行调整治疗。"
            "若出现不适或急症风险，请及时就医或呼叫急救。"
        )

    assistant = "\n".join(lines).strip()
    safe, ometa = sanitize_assistant_output(assistant)
    state["output_safety"] = ometa
    metrics = dict(state.get("metrics", {}))
    metrics["output_safety"] = ometa
    state["metrics"] = metrics

    state["assistant_message"] = safe
    state["messages"] = state.get("messages", []) + [new_message(role="assistant", content=safe)]

    high = bool(risk.get("high_risk"))
    if ometa.get("force_hitl"):
        state["next_action"] = "HUMAN_REVIEW"
        state["human_review_required"] = True
    elif high:
        state["next_action"] = "HUMAN_REVIEW"
        state["human_review_required"] = True
    else:
        state["next_action"] = "COMPLETED"
        state["human_review_required"] = False
    return state

