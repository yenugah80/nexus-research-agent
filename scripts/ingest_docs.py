"""
Ingest local documents (txt/pdf) or URLs into the Nexus RAG vector store.

Usage:
    # Ingest a directory of text files
    python scripts/ingest_docs.py --path ./my_docs/ --collection my_collection

    # Ingest a single file
    python scripts/ingest_docs.py --path ./paper.txt

    # Ingest from a list of URLs
    python scripts/ingest_docs.py --urls https://example.com/doc1 https://example.com/doc2
"""
import argparse
import asyncio
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ.setdefault("ANTHROPIC_API_KEY", "sk-ant-placeholder")

from backend.app.rag.vectorstore import VectorStore
from backend.app.tools.document_reader import fetch_url


def load_text_file(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return {"text": f.read(), "source": path, "title": os.path.basename(path)}


async def load_url(url: str) -> dict:
    text = await fetch_url(url, max_chars=20000)
    return {"text": text, "source": url, "title": url}


async def main():
    parser = argparse.ArgumentParser(description="Ingest documents into Nexus RAG")
    parser.add_argument("--path", help="Path to file or directory")
    parser.add_argument("--urls", nargs="+", help="URLs to fetch and ingest")
    parser.add_argument("--collection", default="default", help="ChromaDB collection name")
    parser.add_argument("--chroma-dir", default="./data/chroma", help="ChromaDB persist dir")
    args = parser.parse_args()

    if not args.path and not args.urls:
        parser.error("Provide --path or --urls")

    documents = []

    if args.path:
        if os.path.isfile(args.path):
            documents.append(load_text_file(args.path))
        elif os.path.isdir(args.path):
            for fname in os.listdir(args.path):
                fpath = os.path.join(args.path, fname)
                if fname.endswith(".txt") and os.path.isfile(fpath):
                    documents.append(load_text_file(fpath))
            print(f"Loaded {len(documents)} .txt files from {args.path}")

    if args.urls:
        url_docs = await asyncio.gather(*[load_url(u) for u in args.urls])
        documents.extend(url_docs)
        print(f"Fetched {len(args.urls)} URLs")

    if not documents:
        print("No documents found to ingest.")
        return

    vs = VectorStore(persist_dir=args.chroma_dir)
    count = vs.add_documents(args.collection, documents)
    print(f"Ingested {count} chunks into collection '{args.collection}'")


if __name__ == "__main__":
    asyncio.run(main())
