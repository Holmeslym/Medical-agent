"""Modular RAG package (Stage B): ingest + rewrite/retrieve/rerank/compress."""

from rag.pipeline.orchestrator import RAGRunResult, run_modular_rag

__all__ = ["RAGRunResult", "run_modular_rag"]
