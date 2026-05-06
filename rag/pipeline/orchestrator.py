"""Modular RAG orchestrator: rewrite → hybrid retrieve → rerank → compress."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

from qdrant_client import QdrantClient

from rag.client import get_qdrant_client
from rag.pipeline.compress import compress_context
from rag.pipeline.rerank import rerank
from rag.pipeline.retrieve import hybrid_retrieve_two_towers
from rag.pipeline.rewrite import rewrite_query


@dataclass
class RAGRunResult:
    rewritten_query: str
    compressed_context: str
    rag_context: list[dict[str, Any]]
    citations: list[dict[str, Any]]
    metrics: dict[str, Any] = field(default_factory=dict)


def _payload_to_rag_chunk(payload: dict[str, Any], text: str) -> dict[str, Any]:
    bbox = payload.get("bbox")
    if not isinstance(bbox, list):
        bbox = [0.0, 0.0, 1.0, 1.0]
    return {
        "doc_id": str(payload.get("doc_id", "")),
        "page": int(payload.get("page", 1)),
        "bbox": [float(x) for x in bbox],
        "text": text,
        "source_hash": str(payload.get("source_hash", "")),
        "parser_version": str(payload.get("parser_version", "")),
        "source": str(payload.get("source", "guideline_pdf")),
        "chunk_id": payload.get("chunk_id"),
        "block_type": payload.get("block_type"),
    }


def _payload_to_citation(payload: dict[str, Any]) -> dict[str, Any]:
    bbox = payload.get("bbox")
    if not isinstance(bbox, list):
        bbox = [0.0, 0.0, 1.0, 1.0]
    return {
        "doc_id": str(payload.get("doc_id", "")),
        "page": int(payload.get("page", 1)),
        "bbox": [float(x) for x in bbox],
        "source_hash": str(payload.get("source_hash", "")),
        "parser_version": str(payload.get("parser_version", "")),
        "source": str(payload.get("source", "guideline_pdf")),
    }


def run_modular_rag(
    *,
    user_query: str,
    patient_context: dict[str, Any],
    client: QdrantClient | None = None,
    top_k: int = 8,
    max_context_tokens: int = 900,
) -> RAGRunResult:
    t_all = time.perf_counter()
    qc = client or get_qdrant_client()

    rewritten = rewrite_query(user_query, patient_context)
    raw_candidates, retr_m = hybrid_retrieve_two_towers(
        qc,
        rewritten_query=rewritten,
        top_k=top_k,
    )

    ranked, rr_m = rerank(rewritten, raw_candidates, top_k=top_k)

    # attach text from payload for compression
    for r in ranked:
        if not r.get("text"):
            r["text"] = str((r.get("payload") or {}).get("text", ""))

    blob, kept_chunks, comp_m = compress_context(
        rewritten,
        ranked,
        max_tokens=max_context_tokens,
    )

    rag_context: list[dict[str, Any]] = []
    citations: list[dict[str, Any]] = []
    for ch in kept_chunks:
        pl = ch.get("payload") or {}
        text = ch.get("text") or str(pl.get("text", ""))
        rag_context.append(_payload_to_rag_chunk(pl, text))
        citations.append(_payload_to_citation(pl))

    metrics: dict[str, Any] = {
        "top_k": top_k,
        "rewrite_ms": 0.0,
        **retr_m,
        **rr_m,
        **comp_m,
        "context_tokens_est": comp_m.get("context_tokens_est"),
        "rag_total_ms": round((time.perf_counter() - t_all) * 1000.0, 3),
    }

    return RAGRunResult(
        rewritten_query=rewritten,
        compressed_context=blob,
        rag_context=rag_context,
        citations=citations,
        metrics=metrics,
    )
