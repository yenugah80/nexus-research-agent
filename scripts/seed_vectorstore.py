"""
Seed the ChromaDB vector store with sample AI research documents
so you can demo RAG retrieval without needing to ingest custom docs.

Usage:
    python scripts/seed_vectorstore.py
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ.setdefault("ANTHROPIC_API_KEY", "sk-ant-placeholder")

from backend.app.rag.vectorstore import VectorStore

SAMPLE_DOCS = [
    {
        "title": "Attention Is All You Need",
        "source": "https://arxiv.org/abs/1706.03762",
        "text": """
The Transformer is a model architecture that relies entirely on an attention mechanism to draw
global dependencies between input and output. The transformer follows an encoder-decoder structure
using stacked self-attention and point-wise, fully connected layers for both the encoder and decoder.
Multi-head attention allows the model to jointly attend to information from different representation
subspaces at different positions. Scaled dot-product attention computes attention weights from query
and key vectors, then uses these to weight the value vectors.
        """,
    },
    {
        "title": "GPT-4 Technical Report",
        "source": "https://arxiv.org/abs/2303.08774",
        "text": """
GPT-4 is a large-scale, multimodal model which can accept image and text inputs and produce text outputs.
GPT-4 exhibits human-level performance on various professional and academic benchmarks. The model was
trained using Reinforcement Learning from Human Feedback (RLHF) to align it with human values and
safety guidelines. GPT-4 shows improved performance on reasoning tasks, code generation, and mathematical
problem solving compared to previous GPT models.
        """,
    },
    {
        "title": "Retrieval Augmented Generation for Knowledge-Intensive NLP Tasks",
        "source": "https://arxiv.org/abs/2005.11401",
        "text": """
Retrieval-Augmented Generation (RAG) combines parametric memory (neural network weights) with
non-parametric memory (a dense vector retrieval index). The model retrieves relevant documents
using a bi-encoder, then conditions generation on both the query and retrieved passages. RAG models
outperform pure parametric models on knowledge-intensive tasks like open-domain question answering
and fact verification because they can access information beyond what is baked into model weights.
        """,
    },
    {
        "title": "Constitutional AI: Harmlessness from AI Feedback",
        "source": "https://arxiv.org/abs/2212.08073",
        "text": """
Constitutional AI (CAI) is a method for training AI systems to be helpful, harmless, and honest
using a set of principles (the constitution). Rather than relying on human feedback for every
harmful behavior, CAI uses the AI itself to critique and revise responses according to constitutional
principles. This allows scaling safety training without proportional increases in human labeling effort.
RLHF using AI feedback (RLAIF) can match or exceed the quality of human feedback in some settings.
        """,
    },
    {
        "title": "LLaMA: Open and Efficient Foundation Language Models",
        "source": "https://arxiv.org/abs/2302.13971",
        "text": """
LLaMA is a collection of foundation language models ranging from 7B to 65B parameters. These models
are trained on trillions of tokens from publicly available datasets. The key finding is that smaller
models trained on more data can match or exceed larger models trained on less data. LLaMA-13B
outperforms GPT-3 (175B) on most benchmarks. The models are released to the research community to
democratize access to large language model research.
        """,
    },
]


def main():
    print("Seeding vector store with sample AI research documents...")
    vs = VectorStore(persist_dir="./data/chroma")
    count = vs.add_documents("default", SAMPLE_DOCS)
    print(f"Seeded {count} chunks into collection 'default'")

    # Quick sanity check
    results = vs.query("default", "attention mechanism transformer", n_results=2)
    print(f"\nSanity check query returned {len(results)} results:")
    for r in results:
        print(f"  [{r['score']:.3f}] {r['title']} — {r['text'][:80]}...")

    print("\nDone! Run the backend and try the /api/research endpoint.")


if __name__ == "__main__":
    main()
