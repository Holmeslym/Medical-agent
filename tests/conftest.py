"""Pytest session setup: in-memory Qdrant + demo KB for hybrid RAG tests."""

from __future__ import annotations

import os

import pytest


@pytest.fixture(scope="session", autouse=True)
def _cdf_inmemory_qdrant_with_demo_kb() -> None:
    """Force isolated :memory: store and ingest demo chunks (bge-m3 encoded)."""
    os.environ["QDRANT_URL"] = ":memory:"

    from rag.client import get_qdrant_client, reset_qdrant_client
    from rag.ingest.demo_kb import ingest_demo_kb

    reset_qdrant_client()
    ingest_demo_kb(get_qdrant_client(), recreate_collection=True)
    yield
    reset_qdrant_client()
