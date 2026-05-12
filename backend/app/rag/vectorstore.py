import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer
from typing import Any
import uuid


class VectorStore:
    """
    Persistent ChromaDB-backed vector store.
    Embedding model runs locally (no API calls, no cost).
    """

    MODEL_NAME = "all-MiniLM-L6-v2"

    def __init__(self, persist_dir: str = "./data/chroma"):
        self._client = chromadb.PersistentClient(
            path=persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self._encoder = SentenceTransformer(self.MODEL_NAME)
        self._collections: dict[str, Any] = {}

    def _get_or_create(self, collection: str):
        if collection not in self._collections:
            self._collections[collection] = self._client.get_or_create_collection(
                name=collection,
                metadata={"hnsw:space": "cosine"},
            )
        return self._collections[collection]

    def add_documents(self, collection: str, documents: list[dict[str, str]]) -> int:
        """
        documents: list of {"text": "...", "source": "...", "title": "..."}
        Chunks are embedded and upserted into ChromaDB.
        """
        col = self._get_or_create(collection)
        chunks = _chunk_documents(documents)

        texts = [c["text"] for c in chunks]
        embeddings = self._encoder.encode(texts, batch_size=64, show_progress_bar=False).tolist()
        ids = [str(uuid.uuid4()) for _ in chunks]
        metadatas = [{"source": c.get("source", ""), "title": c.get("title", "")} for c in chunks]

        col.upsert(ids=ids, embeddings=embeddings, documents=texts, metadatas=metadatas)
        return len(chunks)

    def query(self, collection: str, query_text: str, n_results: int = 5) -> list[dict]:
        col = self._get_or_create(collection)
        embedding = self._encoder.encode([query_text]).tolist()

        results = col.query(
            query_embeddings=embedding,
            n_results=min(n_results, col.count() or 1),
            include=["documents", "metadatas", "distances"],
        )

        output = []
        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            output.append({
                "text": doc,
                "source": meta.get("source", ""),
                "title": meta.get("title", ""),
                "score": round(1 - dist, 4),
            })

        return output

    def close(self) -> None:
        pass  # PersistentClient auto-persists


def _chunk_documents(documents: list[dict], chunk_size: int = 512, overlap: int = 64) -> list[dict]:
    chunks = []
    for doc in documents:
        text = doc.get("text", "")
        words = text.split()
        step = chunk_size - overlap
        for i in range(0, max(len(words), 1), step):
            chunk_words = words[i: i + chunk_size]
            if not chunk_words:
                continue
            chunks.append({
                "text": " ".join(chunk_words),
                "source": doc.get("source", ""),
                "title": doc.get("title", ""),
            })
    return chunks
