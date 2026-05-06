from __future__ import annotations

from agent.state import CDFState, new_message


def human_review_node(state: CDFState) -> CDFState:
    """Human-in-the-loop node.

    - If no review_decision yet: stop and request HUMAN_REVIEW.
    - If decision exists: write an assistant message and set next_action accordingly.
    """
    decision = state.get("review_decision")
    if not decision:
        state["next_action"] = "HUMAN_REVIEW"
        assistant = (
            "已触发人工审核（HITL）：请医生在审核界面选择 approve/reject/reject_replan/escalate。"
            "（AI 辅助，非诊断非处方）"
        )
        state["assistant_message"] = assistant
        state["messages"] = state.get("messages", []) + [new_message(role="assistant", content=assistant)]
        return state

    action = decision.get("action", "approve")
    if action == "approve":
        state["next_action"] = "COMPLETED"
        assistant = "医生已审核通过。本轮随访建议已归档（演示）。"
    elif action == "reject":
        state["next_action"] = "NEED_MORE_INFO"
        assistant = "医生已退回：请补充关键随访信息后再继续（演示）。"
    elif action == "reject_replan":
        state["next_action"] = "REPLAN"
        assistant = "医生要求重新规划：将返回规划步骤并生成新的随访计划（演示）。"
    elif action == "escalate":
        state["next_action"] = "MANUAL_HANDOFF"
        assistant = (
            "医生已选择升级（escalate）：review_decision 已写入 state 并随请求审计字段返回；"
            "请按院内流程人工接手。本轮自动化随访结束（演示）。"
        )
    else:
        state["next_action"] = "MANUAL_HANDOFF"
        assistant = "医生已选择转人工处理。本轮自动化随访流程结束（演示）。"

    state["assistant_message"] = assistant
    state["messages"] = state.get("messages", []) + [new_message(role="assistant", content=assistant)]
    return state

