from __future__ import annotations

import hashlib
import traceback
from typing import Any

from agent.state import CDFState, Citation, PARSER_VERSION
from rag.client import get_qdrant_client
from rag.pipeline.orchestrator import run_modular_rag


def _latest_user_text(state: CDFState) -> str:
    for m in reversed(state.get("messages", [])):
        if m.get("role") == "user":
            return str(m.get("content", ""))
    return ""


def _patient_context(state: CDFState) -> dict[str, Any]:
    return {
        "vitals": state.get("vitals", {}),
        "medications": state.get("medications", []),
        "patient_profile": state.get("patient_profile", {}),
    }


def _placeholder_citation() -> Citation:
    return {
        "doc_id": "cdf-agent/rag-no-hit",
        "page": 0,
        "bbox": [0.0, 0.0, 0.0, 0.0],
        "source_hash": hashlib.sha256(b"cdf-agent-no-guideline-hit").hexdigest(),
        "parser_version": PARSER_VERSION,
        "source": "system",
    }


def _followup_plan_from_rag(
    *,
    compressed: str,
    state: CDFState,
    had_evidence: bool,
) -> dict[str, Any]:
    vitals = state.get("vitals", {})
    bp = vitals.get("blood_pressure") or {}
    if had_evidence and compressed.strip():
        lines = [ln.strip() for ln in compressed.split("\n\n") if ln.strip()]
        tasks: list[dict[str, str]] = []
        for ln in lines[:4]:
            snippet = ln.replace("[", "").split("]", 1)[-1].strip()[:220]
            tasks.append(
                {
                    "item": "结合指南摘录安排随访与监测",
                    "frequency": "按医生确认",
                    "note": snippet,
                }
            )
        tasks.append(
            {
                "item": "家庭血压监测与记录",
                "frequency": "每日或按医嘱",
                "note": "固定时间测量并记录收缩压/舒张压与症状",
            }
        )
        summary = "基于检索到的指南摘录整理随访要点（演示；AI 辅助；需人工审核；不诊断不处方）。"
    else:
        tasks = [
            {
                "item": "补充关键信息或线下就医评估",
                "frequency": "按需",
                "note": "系统未检索到足够指南条款；请医生确认下一步",
            }
        ]
        summary = (
            "未能从指南库检索到可直接引用的条款；以下仅为流程性提示（非诊断），请医生确认或补充采集。"
        )
    return {
        "summary": summary,
        "tasks": tasks,
        "vitals_snapshot": bp,
        "evidence_excerpt": compressed[:1200] if compressed else "",
    }


def planner_node(state: CDFState) -> CDFState:
    """RAG-backed planner: modular pipeline → rag_context + citations + metrics."""
    user_q = _latest_user_text(state) or "高血压随访与血压监测"
    pctx = _patient_context(state)

    metrics = dict(state.get("metrics", {}))

    try:
        res = run_modular_rag(
            user_query=user_q,
            patient_context=pctx,
            client=get_qdrant_client(),
            top_k=8,
            max_context_tokens=900,
        )
        raw_citations: list[Citation] = list(res.citations)  # type: ignore[assignment]
        state["rag_context"] = res.rag_context
        if not raw_citations:
            citations = [_placeholder_citation()]
            had_evidence = False
        else:
            citations = raw_citations
            had_evidence = True

        state["citations"] = citations
        metrics["planner_rag"] = res.metrics
        metrics["tokens"] = {
            "context_tokens_est": res.metrics.get("context_tokens_est"),
            "compress_chunks_used": res.metrics.get("compress_chunks_used"),
            "top_k": res.metrics.get("top_k"),
            "rerank_method": res.metrics.get("rerank_method"),
            "rerank_score_count": len(res.metrics.get("rerank_scores") or []),
            "note": "LLM API tokens 未接入（mock-llm）；上下文用量来自 compress 的 tokens 估算。",
        }
        state["followup_plan"] = _followup_plan_from_rag(
            compressed=res.compressed_context,
            state=state,
            had_evidence=had_evidence,
        )
    except Exception:
        err = traceback.format_exc(limit=3)
        errs = list(state.get("errors", []))
        errs.append({"node": "Planner", "kind": "rag_failure", "detail": err})
        state["errors"] = errs
        state["rag_context"] = []
        state["citations"] = [_placeholder_citation()]
        state["followup_plan"] = _followup_plan_from_rag(
            compressed="",
            state=state,
            had_evidence=False,
        )
        metrics["planner_rag"] = {"error": True}
        metrics["tokens"] = {
            "context_tokens_est": None,
            "note": "RAG 失败或未运行；无上下文 token 估算。",
        }

    state["metrics"] = metrics
    return state
