import pytest
import tempfile
import os

from app.rag.vectorstore import VectorStore, _chunk_documents
from app.rag.retriever import Retriever, reciprocal_rank_fusion


class TestChunking:
    def test_short_text_single_chunk(self):
        docs = [{"text": "Hello world", "source": "test", "title": "Test"}]
        chunks = _chunk_documents(docs, chunk_size=512)
        assert len(chunks) == 1
        assert chunks[0]["text"] == "Hello world"

    def test_long_text_multiple_chunks(self):
        long_text = " ".join([f"word{i}" for i in range(1000)])
        docs = [{"text": long_text, "source": "test", "title": "Long"}]
        chunks = _chunk_documents(docs, chunk_size=100, overlap=20)
        assert len(chunks) > 1

    def test_overlap_creates_continuity(self):
        words = [f"w{i}" for i in range(200)]
        docs = [{"text": " ".join(words), "source": "s", "title": "t"}]
        chunks = _chunk_documents(docs, chunk_size=50, overlap=10)
        # Second chunk should contain some words from first chunk
        first_end = chunks[0]["text"].split()[-5:]
        second_start = chunks[1]["text"].split()[:15]
        overlap_found = any(w in second_start for w in first_end)
        assert overlap_found


class TestVectorStore:
    @pytest.fixture
    def vs(self, tmp_path):
        store = VectorStore(persist_dir=str(tmp_path / "chroma"))
        yield store
        store.close()

    def test_add_and_query(self, vs):
        docs = [
            {"text": "The transformer architecture uses attention mechanisms.", "source": "paper1", "title": "Attention"},
            {"text": "Convolutional neural networks excel at image recognition.", "source": "paper2", "title": "CNN"},
            {"text": "Recurrent networks process sequential data over time.", "source": "paper3", "title": "RNN"},
        ]
        count = vs.add_documents("test_col", docs)
        assert count >= 1

        results = vs.query("test_col", "attention mechanism", n_results=2)
        assert len(results) >= 1
        assert "score" in results[0]
        assert "text" in results[0]

    def test_query_empty_collection(self, vs):
        # Should not raise even with empty collection
        results = vs.query("empty_col", "anything", n_results=5)
        assert isinstance(results, list)


class TestRRF:
    def test_merges_rankings(self):
        list1 = [{"text": "doc_a"}, {"text": "doc_b"}, {"text": "doc_c"}]
        list2 = [{"text": "doc_c"}, {"text": "doc_a"}, {"text": "doc_d"}]
        merged = reciprocal_rank_fusion([list1, list2])
        texts = [d["text"] for d in merged]
        # doc_a and doc_c appear in both lists — they should rank highest
        assert "doc_a" in texts[:2] or "doc_c" in texts[:2]
