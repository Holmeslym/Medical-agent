"""Local BAAI/bge-m3 encoder (FlagEmbedding): dense + sparse for hybrid retrieval."""

from __future__ import annotations

import os
import time
from typing import Any

import numpy as np

_model = None


def _load_model():
    global _model
    if _model is None:
        from FlagEmbedding import BGEM3FlagModel

        use_fp16 = os.environ.get("BGE_M3_FP16", "1").lower() in {"1", "true", "yes"}
        _model = BGEM3FlagModel("BAAI/bge-m3", use_fp16=use_fp16)
    return _model


def encode_texts(
    texts: list[str],
    *,
    batch_size: int = 8,
) -> dict[str, Any]:
    """Return dense_vecs (np.ndarray) + lexical_weights (list[dict])."""
    t0 = time.perf_counter()
    model = _load_model()
    out = model.encode(
        texts,
        batch_size=batch_size,
        max_length=8192,
        return_dense=True,
        return_sparse=True,
        return_colbert_vecs=False,
    )
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    if "dense_vecs" not in out and "dense_embeddings" in out:
        out["dense_vecs"] = out["dense_embeddings"]
    out["_encode_ms"] = elapsed_ms
    return out


def encode_single(text: str) -> tuple[np.ndarray, dict[str, float] | None]:
    out = encode_texts([text], batch_size=1)
    dense = out["dense_vecs"][0]
    lex_list = out.get("lexical_weights") or []
    lexical = lex_list[0] if lex_list else None
    return dense, lexical
