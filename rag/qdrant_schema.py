"""Single source of truth for Qdrant collection + named vectors (蓝图 §4.0.D)."""

from __future__ import annotations

from qdrant_client.http import models

# Collection / vector names (must stay aligned across ingest, retrieve, schema)
COLLECTION_GUIDELINES = "guidelines"
VECTOR_DENSE = "dense"
VECTOR_SPARSE = "sparse"

# BAAI/bge-m3 dense dimension (FlagEmbedding default)
DENSE_DIM = 1024


def collection_params() -> tuple[
    dict[str, models.VectorParams],
    dict[str, models.SparseVectorParams],
]:
    dense_cfg = {
        VECTOR_DENSE: models.VectorParams(
            size=DENSE_DIM,
            distance=models.Distance.COSINE,
        )
    }
    sparse_cfg = {VECTOR_SPARSE: models.SparseVectorParams()}
    return dense_cfg, sparse_cfg
