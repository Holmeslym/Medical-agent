"""Encode chunks with bge-m3 and upsert into Qdrant (dense + sparse)."""

from __future__ import annotations

import time
import uuid
from typing import Any

from qdrant_client import QdrantClient
from qdrant_client.http import models

from rag.embedding import encode_texts
from rag.qdrant_schema import COLLECTION_GUIDELINES, VECTOR_DENSE, VECTOR_SPARSE
from rag.sparse_utils import lexical_weights_to_sparse


def upsert_chunks(
    client: QdrantClient,
    chunks: list[dict[str, Any]],
    *,
    parser_version: str,
    source_default: str,
    disease_default: str | None,
    batch_encode: int = 8,
) -> dict[str, Any]:
    texts = [c["text"] for c in chunks]
    t0 = time.perf_counter()
    enc = encode_texts(texts, batch_size=batch_encode)
    enc_ms = enc.pop("_encode_ms", None)

    dense = enc["dense_vecs"]
    lexical_list = enc.get("lexical_weights") or []

    points: list[models.PointStruct] = []
    for i, ch in enumerate(chunks):
        lex = lexical_list[i] if i < len(lexical_list) else {}
        sv = lexical_weights_to_sparse(lex if isinstance(lex, dict) else {})
        payload = {
            "doc_id": ch["doc_id"],
            "page": ch["page"],
            "bbox": ch["bbox"],
            "block_type": ch.get("block_type", "text"),
            "source_hash": ch["source_hash"],
            "parser_version": parser_version,
            "source": ch.get("source") or source_default,
            "text": ch["text"],
            "chunk_id": ch.get("chunk_id"),
            "chunk_index": ch.get("chunk_index"),
            "section_path": ch.get("section_path"),
        }
        if disease_default is not None:
            payload["disease"] = ch.get("disease") or disease_default

        vec: dict[str, Any] = {
            VECTOR_DENSE: dense[i].tolist(),
        }
        if sv is not None:
            vec[VECTOR_SPARSE] = sv

        points.append(
            models.PointStruct(
                id=str(uuid.uuid4()),
                vector=vec,
                payload=payload,
            )
        )

    if points:
        client.upsert(collection_name=COLLECTION_GUIDELINES, points=points)

    return {
        "upserted": len(points),
        "encode_ms": round(float(enc_ms or 0.0), 3),
        "upsert_total_ms": round((time.perf_counter() - t0) * 1000.0, 3),
    }
