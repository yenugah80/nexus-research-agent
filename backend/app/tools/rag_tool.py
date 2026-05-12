"""
Thin shim that exposes RAG retrieval as a Claude tool.
The vectorstore instance is injected at startup via app.state.
"""
from __future__ import annotations

_vectorstore = None


def set_vectorstore(vs) -> None:
    global _vectorstore
    _vectorstore = vs


async def rag_retrieve(query: str, collection: str = "default", n_results: int = 5) -> list[dict]:
    if _vectorstore is None:
        return [{"error": "VectorStore not initialized"}]

    results = _vectorstore.query(
        collection=collection,
        query_text=query,
        n_results=n_results,
    )
    return results
