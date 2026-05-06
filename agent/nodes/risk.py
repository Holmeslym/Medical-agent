from __future__ import annotations

from agent.state import CDFState, MODEL_NAME


def _rule_narrative(*, level: str, reasons: list[str], high_risk: bool) -> str:
    """非诊断性说明：规则层结论 + 可对接 LLM 的解释占位（演示不调用外部 LLM）。"""
    bits = [
        "（规则层）本次风险评估仅基于演示阈值与结构化指标，不构成诊断。",
        f"风险分层：{level}。",
    ]
    if reasons:
        bits.append("命中要点：" + "；".join(reasons[:3]) + "。")
    if high_risk:
        bits.append(
            "建议尽快由医生面诊评估是否需要急诊处理；若出现胸痛、明显神经症状、意识改变等，请立即就医或拨打急救电话。"
        )
    else:
        bits.append("下一步请以医生确认的随访方案为准，本输出仅为辅助信息。")
    return "".join(bits)


def risk_node(state: CDFState) -> CDFState:
    """Rule-based risk gate + narrative explanation (LLM layer stub: no external call)."""
    vitals = state.get("vitals", {})
    bp = vitals.get("blood_pressure") or {}
    sbp = bp.get("sbp")
    dbp = bp.get("dbp")

    level = "unknown"
    reasons: list[str] = []
    high_risk = False
    rule_hits: list[str] = []

    if isinstance(sbp, int) and isinstance(dbp, int):
        if sbp >= 180 or dbp >= 120:
            level = "high"
            high_risk = True
            reasons.append("血压读数达到极高风险阈值（演示规则）")
            rule_hits.append("bp_crisis_threshold")
        elif sbp >= 160 or dbp >= 100:
            level = "medium"
            reasons.append("血压读数偏高，建议人工复核（演示规则）")
            rule_hits.append("bp_elevated_threshold")
        else:
            level = "low"
            reasons.append("未发现明显高风险阈值命中（演示规则）")
    else:
        level = "unknown"
        reasons.append("血压数据不完整，需补充后评估")

    narrative = _rule_narrative(level=level, reasons=reasons, high_risk=high_risk)
    state["risk_flags"] = {
        "level": level,
        "reasons": reasons,
        "high_risk": high_risk,
        "rule_hits": rule_hits,
        "layers": {
            "rules": {"hits": rule_hits, "summary": reasons[:5]},
            "llm_explanation": None,
            "model": MODEL_NAME,
        },
        "narrative_explanation": narrative,
    }
    state["human_review_required"] = bool(high_risk)
    if high_risk:
        state["next_action"] = "HUMAN_REVIEW"
    return state

