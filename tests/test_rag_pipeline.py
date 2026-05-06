from __future__ import annotations

import os

import pytest

from rag.client import get_qdrant_client
from rag.pipeline.orchestrator import run_modular_rag


@pytest.mark.skipif(
    os.environ.get("CDF_SKIP_BGE", "").lower() in {"1", "true", "yes"},
    reason="Set CDF_SKIP_BGE=0 to run embedding-backed tests",
)
def test_modular_rag_returns_citation_shape_and_metrics() -> None:
    os.environ.setdefault("QDRANT_URL", ":memory:")
    out = run_modular_rag(
        user_query="我今天血压很高，社区随访要注意什么？",
        patient_context={
            "vitals": {"blood_pressure": {"sbp": 150, "dbp": 95, "unit": "mmHg"}},
            "medications": [],
            "patient_profile": {},
        },
        client=get_qdrant_client(),
        top_k=4,
        max_context_tokens=400,
    )
    assert out.metrics.get("top_k") == 4
    assert "rag_total_ms" in out.metrics
    assert isinstance(out.citations, list)
    if out.citations:
        c0 = out.citations[0]
        for k in ["doc_id", "page", "bbox", "source_hash", "parser_version", "source"]:
            assert k in c0
