"""Tiny deterministic KB for tests / smoke (hybrid vectors via bge-m3)."""

from __future__ import annotations

import hashlib
import uuid
from typing import Any

from qdrant_client import QdrantClient

from agent.state import PARSER_VERSION

from rag.ingest.upsert import upsert_chunks
from rag.qdrant_collection import ensure_guidelines_collection


def demo_chunks() -> list[dict[str, Any]]:
    """Short hypertension follow-up snippets aligned with domain demo tone."""
    texts = [
        (
            "社区高血压随访：建议家庭血压监测（HBPM），固定时间测量并记录收缩压/舒张压；"
            "血压明显升高且伴胸痛、意识或肢体无力等危险信号时，应线下急诊评估，不依赖线上对话处置。"
        ),
        (
            "随访频次（演示归纳）：血压达标且稳定可每 1～3 个月随访；未达标或波动大可 2～4 周复评；"
            "具体节奏须由医生个体化确认。"
        ),
        (
            "生活方式：限盐、循序渐进运动、戒烟限酒、关注睡眠与情绪；演示系统不给出具体药物剂量或换药方案。"
        ),
    ]
    metas = [
        {"page": 1, "bbox": [0.0, 0.0, 1.0, 0.3], "section_path": "demo/htn_followup"},
        {"page": 1, "bbox": [0.0, 0.3, 1.0, 0.65], "section_path": "demo/htn_frequency"},
        {"page": 2, "bbox": [0.1, 0.1, 0.9, 0.4], "section_path": "demo/lifestyle"},
    ]
    out: list[dict[str, Any]] = []
    for text, meta in zip(texts, metas, strict=True):
        norm = " ".join(text.split())
        out.append(
            {
                "chunk_id": str(uuid.uuid4()),
                "doc_id": "kb_sh_htn_followup_demo",
                "page": meta["page"],
                "bbox": meta["bbox"],
                "block_type": "markdown_section",
                "text": text,
                "source_hash": hashlib.sha256(norm.encode("utf-8")).hexdigest(),
                "section_path": meta["section_path"],
                "source": "guideline_demo_cn",
                "disease": "htn",
            }
        )
    return out


def ingest_demo_kb(client: QdrantClient, *, recreate_collection: bool = True) -> dict[str, Any]:
    """Ensure collection exists and upsert demo chunks (for pytest :memory:)."""
    ensure_guidelines_collection(client, recreate=recreate_collection)
    chunks = demo_chunks()
    return upsert_chunks(
        client,
        chunks,
        parser_version=PARSER_VERSION,
        source_default="guideline_demo_cn",
        disease_default="htn",
    )
