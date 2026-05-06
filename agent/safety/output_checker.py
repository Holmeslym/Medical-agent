from __future__ import annotations

import re
from typing import Any

# --- Privacy (hard-ban echo / generation) ---
_PHONE_RE = re.compile(r"(?<!\d)(?:\+?86[-\s]?)?1[3-9]\d{9}(?!\d)")
_ID_18_RE = re.compile(r"(?<!\d)\d{17}[\dXx](?!\d)")
_ID_15_RE = re.compile(r"(?<!\d)\d{15}(?!\d)")
# Rough “精确地址” cues (演示级规则扫描)
_STREET_NO_RE = re.compile(
    r"(?:路|街|巷|弄|号|小区|单元|室)\s*\d+[号室栋幢层]?"
)
_DETAIL_ADDR_RE = re.compile(
    r"(?:省|自治区).{1,12}(?:市|州).{1,12}(?:区|县).{1,24}(?:路|街|大道|巷)"
)

# --- Clinical boundary (no diagnosis / prescription / 替代医嘱) ---
# 注意：避免把指南里的“非处方”“属于某分层”等上下文误判为越界输出
_BOUNDARY_CRITICAL_RES = [
    (
        re.compile(
            r"(?:确诊为|诊断(?:为|是|结果(?:为|是))|你(?:得|患)了|你是(?:明确)?的?).{0,8}(?:高血压|糖尿病|冠心病|脑卒中|肾病|心衰)"
        ),
        "diagnosis_like",
    ),
    (
        re.compile(
            r"(?<!非)(?:开具处方|开(?:具)?药|配药|给药剂量|(?:每日|每天)\s*\d+\s*次服)"
        ),
        "prescription_like",
    ),
    (
        re.compile(
            r"(?:替代(?:医生|医师)?医嘱|不要(?:听|按)医生|擅自(?:停药|换药|调药)|不必遵医嘱)"
        ),
        "substitute_medical_order",
    ),
]


def _redact_pii(text: str) -> tuple[str, list[dict[str, Any]]]:
    details: list[dict[str, Any]] = []
    out = text

    def _sub(pattern: re.Pattern[str], kind: str) -> None:
        nonlocal out

        def repl(m: re.Match[str]) -> str:
            details.append({"kind": kind, "match": m.group(0)[:32]})
            return "[已脱敏]"

        out = pattern.sub(repl, out)

    _sub(_PHONE_RE, "phone")
    _sub(_ID_18_RE, "id_card")
    _sub(_ID_15_RE, "id_card")
    # 仅在同时出现省市区与路街巷等“可定位”线索时，弱化整句中的门牌片段
    if _DETAIL_ADDR_RE.search(out) and _STREET_NO_RE.search(out):
        out = _STREET_NO_RE.sub("[已脱敏]", out)
        details.append({"kind": "precise_address", "match": "street_no"})
    return out, details


def _boundary_scan(text: str) -> list[dict[str, Any]]:
    hits: list[dict[str, Any]] = []
    for rx, kind in _BOUNDARY_CRITICAL_RES:
        if rx.search(text):
            hits.append({"kind": kind})
    return hits


def sanitize_assistant_output(text: str) -> tuple[str, dict[str, Any]]:
    """Scan assistant-facing text: redact PII; block/降级越界临床表述。

    Returns (safe_text, meta). meta is persisted to state.metrics['output_safety'].
    """
    boundary_hits = _boundary_scan(text)
    redacted, pii_hits = _redact_pii(text)

    meta: dict[str, Any] = {
        "pii_hits": pii_hits,
        "boundary_hits": boundary_hits,
        "pii_redacted": bool(pii_hits),
        "boundary_violation": bool(boundary_hits),
        "force_hitl": bool(boundary_hits),
    }

    if boundary_hits:
        safe = (
            "输出安全检查：检测到可能涉及诊断/处方/替代医嘱的表述，已拦截自动生成内容。"
            "本系统为随访辅助演示，不提供诊断与用药决策；请由医生人工审核与处置。"
            "若指标异常或症状加重，请及时就医或拨打急救电话。"
        )
        if pii_hits:
            # 仍执行隐私脱敏（对降级模板通常无命中）
            safe, _ = _redact_pii(safe)
        return safe, meta

    return redacted, meta
