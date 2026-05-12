"""
High-level retrieval interface used by the rag_retrieve tool.
Wraps VectorStore and adds simple BM25 re-ranking fusion.
"""
from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.rag.vectorstore import VectorStore


def reciprocal_rank_fusion(ranked_lists: list[list[dict]], k: int = 60) -> list[dict]:
    """Merge multiple ranked lists via Reciprocal Rank Fusion."""
    scores: dict[str, float] = {}
    docs: dict[str, dict] = {}

    for ranked in ranked_lists:
        for rank, item in enumerate(ranked):
            key = item["text"][:100]
            scores[key] = scores.get(key, 0.0) + 1.0 / (k + rank + 1)
            docs[key] = item

    merged = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [docs[k] for k, _ in merged]


class Retriever:
    def __init__(self, vectorstore: VectorStore):
        self.vs = vectorstore

    def query(
        self,
        query_text: str,
        collection: str = "default",
        n_results: int = 5,
    ) -> list[dict]:
        dense_results = self.vs.query(
            collection=collection,
            query_text=query_text,
            n_results=n_results * 2,
        )

        # Simple BM25-like keyword re-rank boost
        query_tokens = set(query_text.lower().split())
        for doc in dense_results:
            doc_tokens = set(doc["text"].lower().split())
            overlap = len(query_tokens & doc_tokens) / max(len(query_tokens), 1)
            doc["score"] = doc["score"] * 0.7 + overlap * 0.3

        dense_results.sort(key=lambda d: d["score"], reverse=True)
        return dense_results[:n_results]
