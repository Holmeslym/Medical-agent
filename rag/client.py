"""Process-wide Qdrant client singleton (required for :memory: reuse in tests)."""

from __future__ import annotations

import os

from qdrant_client import QdrantClient

_client: QdrantClient | None = None


def qdrant_url() -> str:
    return os.environ.get("QDRANT_URL", "http://127.0.0.1:6333").strip()


def get_qdrant_client() -> QdrantClient:
    global _client
    if _client is None:
        url = qdrant_url()
        if url == ":memory:":
            _client = QdrantClient(":memory:")
        else:
            _client = QdrantClient(url)
    return _client


def reset_qdrant_client() -> None:
    global _client
    _client = None
