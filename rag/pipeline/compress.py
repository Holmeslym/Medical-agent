"""Contextual compression: budget chunks by estimated tokens (chars heuristic)."""

from __future__ import annotations

import time
from typing import Any


def _est_tokens(text: str) -> int:
    # Chinese-heavy text: conservative chars/1.5
    if not text:
        return 0
    return max(1, int(len(text) / 1.5))


def compress_context(
    query: str,
    chunks: list[dict[str, Any]],
    *,
    max_tokens: int,
) -> tuple[str, list[dict[str, Any]], dict[str, Any]]:
    _ = query
    t0 = time.perf_counter()
    kept: list[dict[str, Any]] = []
    parts: list[str] = []
    used = 0
    for ch in chunks:
        text = ch.get("text") or ""
        cost = _est_tokens(text)
        if used + cost > max_tokens and kept:
            break
        kept.append(ch)
        doc_id = (ch.get("payload") or {}).get("doc_id", "")
        parts.append(f"[{doc_id}] {text}".strip())
        used += cost
        if used >= max_tokens:
            break

    blob = "\n\n".join(parts).strip()
    metrics = {
        "context_tokens_est": used,
        "context_chars": len(blob),
        "compress_chunks_used": len(kept),
        "compress_ms": round((time.perf_counter() - t0) * 1000.0, 3),
    }
    return blob, kept, metrics
