"""Split markdown into overlapping chunks with stable metadata."""

from __future__ import annotations

import hashlib
import re
import uuid
from pathlib import Path
from typing import Any


def stable_doc_id(rel_path: str) -> str:
    return "kb_" + hashlib.sha256(rel_path.encode("utf-8")).hexdigest()[:16]


def _strip_front_matter(text: str) -> str:
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            return parts[2].lstrip("\n")
    return text


def chunk_markdown_file(
    path: Path,
    *,
    rel_path: str,
    max_chars: int = 900,
    overlap: int = 80,
) -> list[dict[str, Any]]:
    raw = path.read_text(encoding="utf-8")
    body = _strip_front_matter(raw)
    doc_id = stable_doc_id(rel_path)

    sections = re.split(r"(?m)^#{1,3}\s+.+$", body)
    blocks: list[str] = []
    for sec in sections:
        s = sec.strip()
        if len(s) < 20:
            continue
        # further split long sections by paragraphs
        paras = [p.strip() for p in re.split(r"\n{2,}", s) if len(p.strip()) >= 10]
        buf = ""
        for p in paras:
            if len(buf) + len(p) + 1 <= max_chars:
                buf = (buf + "\n\n" + p).strip()
            else:
                if buf:
                    blocks.append(buf)
                buf = p
                while len(buf) > max_chars:
                    blocks.append(buf[:max_chars])
                    buf = buf[max_chars - overlap :]
        if buf:
            blocks.append(buf)

    if not blocks:
        blocks = [body[:max_chars]]

    out: list[dict[str, Any]] = []
    for i, text in enumerate(blocks):
        norm = re.sub(r"\s+", " ", text.strip())
        source_hash = hashlib.sha256(norm.encode("utf-8")).hexdigest()
        out.append(
            {
                "chunk_id": str(uuid.uuid4()),
                "doc_id": doc_id,
                "page": 1,
                "bbox": [0.0, 0.0, 1.0, 1.0],
                "block_type": "markdown_section",
                "text": text.strip(),
                "chunk_index": i,
                "source_hash": source_hash,
                "section_path": rel_path,
            }
        )
    return out
