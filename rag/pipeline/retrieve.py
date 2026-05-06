"""Hybrid retrieve: named dense + sparse in Qdrant; fusion via caller (RRF in rerank)."""

from __future__ import annotations

import time
from typing import Any

from qdrant_client import QdrantClient
from qdrant_client.http import models

from rag.embedding import encode_single
from rag.qdrant_schema import COLLECTION_GUIDELINES, VECTOR_DENSE, VECTOR_SPARSE
from rag.sparse_utils import lexical_weights_to_sparse


def hybrid_retrieve_two_towers(
    client: QdrantClient,
    *,
    rewritten_query: str,
    top_k: int,
    retrieve_factor: int = 3,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Return candidate chunks with scores from dense-only and sparse-only searches.

    Both channels use the same bge-m3 encoding (dense + lexical_weights); no BM25.
    """
    t0 = time.perf_counter()
    dense_vec, lexical = encode_single(rewritten_query)
    enc_ms = (time.perf_counter() - t0) * 1000.0

    lim = max(top_k * retrieve_factor, top_k)
    sparse_sv = lexical_weights_to_sparse(lexical)

    dense_hits = client.search(
        collection_name=COLLECTION_GUIDELINES,
        query_vector=models.NamedVector(name=VECTOR_DENSE, vector=dense_vec.tolist()),
        limit=lim,
        with_payload=True,
    )

    sparse_hits: list[Any] = []
    if sparse_sv is not None:
        sparse_hits = client.search(
            collection_name=COLLECTION_GUIDELINES,
            query_vector=models.NamedSparseVector(
                name=VECTOR_SPARSE,
                vector=sparse_sv,
            ),
            limit=lim,
            with_payload=True,
        )

    metrics: dict[str, Any] = {
        "retrieve_encode_ms": round(enc_ms, 3),
        "dense_hits": len(dense_hits),
        "sparse_hits": len(sparse_hits),
        "top_k_requested": top_k,
    }

    candidates: list[dict[str, Any]] = []
    point_ids: list[str] = []

    def pack(hit: Any, channel: str) -> None:
        pid = str(hit.id)
        payload = hit.payload or {}
        candidates.append(
            {
                "point_id": pid,
                "score": float(hit.score),
                "payload": payload,
                "text": str(payload.get("text", "")),
                "channel": channel,
            }
        )
        point_ids.append(pid)

    for h in dense_hits:
        pack(h, "dense")
    for h in sparse_hits:
        pack(h, "sparse")

    metrics["retrieve_total_ms"] = round((time.perf_counter() - t0) * 1000.0, 3)
    return candidates, metrics
