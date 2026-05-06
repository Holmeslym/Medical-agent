"""RRF fusion on two retrieval lists + light dedup; optional score carry-over."""

from __future__ import annotations

from typing import Any


def _rrf_fuse(
    ranked_ids: list[list[str]],
    *,
    k: int = 60,
) -> dict[str, float]:
    scores: dict[str, float] = {}
    for ranking in ranked_ids:
        for rank, pid in enumerate(ranking):
            scores[pid] = scores.get(pid, 0.0) + 1.0 / (k + rank + 1)
    return scores


def rerank(
    query: str,
    candidates: list[dict[str, Any]],
    *,
    top_k: int,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Dedup by point_id, split dense/sparse order lists, RRF, keep top_k."""
    _ = query  # reserved for cross-encoder upgrades
    if not candidates:
        return [], {
            "rerank_method": "none",
            "rerank_scores": [],
            "fused_point_count": 0,
        }
    by_channel: dict[str, list[str]] = {"dense": [], "sparse": []}
    by_id: dict[str, dict[str, Any]] = {}

    for c in candidates:
        pid = c["point_id"]
        ch = c.get("channel", "dense")
        if pid not in by_id:
            by_id[pid] = {**c, "rerank_channels": {ch: c["score"]}}
        else:
            by_id[pid]["rerank_channels"][ch] = c["score"]
        if ch in by_channel and pid not in by_channel[ch]:
            by_channel[ch].append(pid)

    # Preserve first-seen search order per channel for RRF input
    dense_order: list[str] = []
    sparse_order: list[str] = []
    seen_d: set[str] = set()
    seen_s: set[str] = set()
    for c in candidates:
        pid = c["point_id"]
        if c.get("channel") == "dense" and pid not in seen_d:
            dense_order.append(pid)
            seen_d.add(pid)
        if c.get("channel") == "sparse" and pid not in seen_s:
            sparse_order.append(pid)
            seen_s.add(pid)

    ranked_lists = [dense_order, sparse_order] if sparse_order else [dense_order]
    fused = _rrf_fuse(ranked_lists)

    ordered = sorted(fused.items(), key=lambda x: -x[1])[:top_k]
    out: list[dict[str, Any]] = []
    rscores: list[float] = []
    for pid, rrf_score in ordered:
        row = dict(by_id[pid])
        row["rerank_score"] = float(rrf_score)
        out.append(row)
        rscores.append(float(rrf_score))

    meta = {
        "rerank_method": "rrf" if sparse_order else "dense_only",
        "rerank_scores": rscores,
        "fused_point_count": len(fused),
    }
    return out, meta
