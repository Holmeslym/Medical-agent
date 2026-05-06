"""Map bge-m3 lexical_weights to Qdrant SparseVector (same fn for ingest + query)."""

from __future__ import annotations

import zlib
from typing import Any

from qdrant_client.http import models

# Deterministic string -> uint32 index for Qdrant sparse indices (no external BM25).
_MOD = 2**31 - 1


def token_key_to_index(token: str) -> int:
    return zlib.crc32(token.encode("utf-8")) % _MOD


def lexical_weights_to_sparse(
    lexical: dict[str, float] | None,
) -> models.SparseVector | None:
    if not lexical:
        return None
    merged: dict[int, float] = {}
    for tok, w in lexical.items():
        if w == 0.0:
            continue
        idx = token_key_to_index(tok)
        merged[idx] = merged.get(idx, 0.0) + float(w)
    if not merged:
        return None
    indices = sorted(merged.keys())
    values = [merged[i] for i in indices]
    return models.SparseVector(indices=indices, values=values)


def sparse_vector_to_dict(sv: models.SparseVector) -> dict[str, Any]:
    return {"indices": list(sv.indices), "values": list(sv.values)}
