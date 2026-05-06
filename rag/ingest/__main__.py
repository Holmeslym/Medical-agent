"""CLI: ingest domain knowledge base markdown into Qdrant guidelines collection."""

from __future__ import annotations

import argparse
from pathlib import Path

from agent.state import PARSER_VERSION

from rag.client import get_qdrant_client, reset_qdrant_client, qdrant_url
from rag.ingest.chunking import chunk_markdown_file
from rag.ingest.upsert import upsert_chunks
from rag.qdrant_collection import ensure_guidelines_collection


def _collect_md_files(root: Path) -> list[tuple[Path, str]]:
    out: list[tuple[Path, str]] = []
    for p in sorted(root.rglob("*.md")):
        rel = str(p.relative_to(root)).replace("\\", "/")
        out.append((p, rel))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="Ingest markdown KB into Qdrant (bge-m3 hybrid).")
    ap.add_argument(
        "--kb-root",
        type=Path,
        default=Path("domain/materials/01_知识库"),
        help="Root folder of markdown knowledge files",
    )
    ap.add_argument(
        "--recreate-collection",
        action="store_true",
        help="Delete and recreate the guidelines collection",
    )
    ap.add_argument(
        "--source-tag",
        default="guideline_demo_cn",
        help="Default payload source field",
    )
    ap.add_argument(
        "--disease",
        default="htn",
        help="Default disease tag (optional payload)",
    )
    args = ap.parse_args()

    reset_qdrant_client()
    client = get_qdrant_client()
    ensure_guidelines_collection(client, recreate=args.recreate_collection)

    root = args.kb_root
    if not root.is_dir():
        raise SystemExit(f"kb-root not found: {root}")

    files = _collect_md_files(root)
    if not files:
        raise SystemExit(f"No .md files under {root}")

    all_chunks: list[dict] = []
    for path, rel in files:
        chunks = chunk_markdown_file(path, rel_path=rel)
        for c in chunks:
            c.setdefault("source", args.source_tag)
            c.setdefault("disease", args.disease)
        all_chunks.extend(chunks)

    stats = upsert_chunks(
        client,
        all_chunks,
        parser_version=PARSER_VERSION,
        source_default=args.source_tag,
        disease_default=args.disease,
    )
    print(f"Qdrant URL: {qdrant_url()}")
    print(f"Files: {len(files)}  Chunks: {len(all_chunks)}  Upserted: {stats['upserted']}")
    print(f"Encode ms: {stats['encode_ms']}  Total ms: {stats['upsert_total_ms']}")


if __name__ == "__main__":
    main()
