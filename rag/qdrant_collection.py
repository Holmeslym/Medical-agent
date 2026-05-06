"""Create guidelines collection if missing (dense + sparse named vectors)."""

from __future__ import annotations

from qdrant_client import QdrantClient
from qdrant_client.http import models

from rag.qdrant_schema import COLLECTION_GUIDELINES, collection_params


def ensure_guidelines_collection(client: QdrantClient, *, recreate: bool = False) -> None:
    dense_cfg, sparse_cfg = collection_params()
    names = {c.name for c in client.get_collections().collections}
    if COLLECTION_GUIDELINES in names:
        if recreate:
            client.delete_collection(COLLECTION_GUIDELINES)
        else:
            return

    client.create_collection(
        collection_name=COLLECTION_GUIDELINES,
        vectors_config=dense_cfg,
        sparse_vectors_config=sparse_cfg,
        optimizers_config=models.OptimizersConfigDiff(default_segment_number=2),
    )
