"""Query rewrite: combine user intent with structured patient context."""

from __future__ import annotations

from typing import Any


def rewrite_query(user_query: str, patient_context: dict[str, Any]) -> str:
    parts: list[str] = []
    q = (user_query or "").strip()
    if q:
        parts.append(q)

    vitals = patient_context.get("vitals") or {}
    bp = vitals.get("blood_pressure") or {}
    if isinstance(bp.get("sbp"), int) and isinstance(bp.get("dbp"), int):
        parts.append(f"血压 {bp['sbp']}/{bp['dbp']} {bp.get('unit', 'mmHg')}")

    meds = patient_context.get("medications") or []
    if isinstance(meds, list) and meds:
        parts.append("用药信息已提供（检索用药依从与随访要点）")

    disease = (patient_context.get("patient_profile") or {}).get("disease") or (
        patient_context.get("patient_profile") or {}
    ).get("primary_condition")
    if disease:
        parts.append(f"病种/情形：{disease}")
    else:
        parts.append("高血压社区随访与血压监测")

    return "；".join(parts)
