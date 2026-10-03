"""
rag/indexer.py
==============
Structure-Aware Hybrid Indexing Engine.

Indexes 129 pre-chunked website sections into:
1. Dense Vector Store (Qdrant local storage via langchain-qdrant using Google Gemini embeddings)
2. Sparse Keyword Store (BM25Okapi via rank-bm25)

Separation of Concerns:
- rag/chunker.py:  creates chunks
- rag/indexer.py:  indexes chunks
- future retriever.py: queries indexes
"""

from __future__ import annotations

import json
import os
import pickle
import re
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

# Safely handle Windows stdout console encoding
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
from rank_bm25 import BM25Okapi

# Resolve Paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CHUNKS_PATH = PROJECT_ROOT / "rag" / "output" / "chunks" / "all_chunks.json"
INDEXES_DIR = PROJECT_ROOT / "rag" / "output" / "indexes"
DENSE_DIR = INDEXES_DIR / "dense" / "qdrant"
BM25_DIR = INDEXES_DIR / "bm25"
MANIFEST_PATH = INDEXES_DIR / "manifest.json"

# Load environment configuration
load_dotenv(PROJECT_ROOT / ".env")


def tokenize_text(text: str) -> List[str]:
    """Standard lowercase alphanumeric tokenizer for BM25."""
    return re.findall(r"\w+", text.lower())


def build_deterministic_uuid(chunk_id: str) -> str:
    """Generate a stable, deterministic UUID5 for Qdrant point IDs from chunk_id."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, chunk_id))


def load_chunks() -> List[Dict[str, Any]]:
    """Load all 129 website chunks from all_chunks.json."""
    if not CHUNKS_PATH.exists():
        raise FileNotFoundError(f"Chunks file not found at: {CHUNKS_PATH}")
    with open(CHUNKS_PATH, "r", encoding="utf-8") as f:
        chunks = json.load(f)
    return chunks


def embed_documents_with_retry(
    embeddings: GoogleGenerativeAIEmbeddings,
    texts: List[str],
    max_retries: int = 5,
) -> List[List[float]]:
    """
    Embed texts with resilient retry handling for Gemini API rate limits (100 RPM free tier).
    Extracts the exact retry delay requested by the API error message.
    """
    for attempt in range(1, max_retries + 1):
        try:
            return embeddings.embed_documents(texts)
        except Exception as e:
            err_str = str(e)
            if "RESOURCE_EXHAUSTED" in err_str or "429" in err_str:
                wait_sec = 20.0
                match = re.search(r"retry in (\d+(?:\.\d+)?)s", err_str)
                if match:
                    wait_sec = float(match.group(1)) + 2.0
                print(
                    f"  [!] Rate limit encountered. Sleeping {wait_sec:.1f}s before retry (attempt {attempt}/{max_retries})..."
                )
                time.sleep(wait_sec)
            else:
                raise
    raise RuntimeError("Failed to embed documents after maximum retries.")


def build_dense_index(
    chunks: List[Dict[str, Any]],
    embeddings: GoogleGenerativeAIEmbeddings,
    collection_name: str = "website_chunks",
    storage_path: Path = DENSE_DIR,
) -> int:
    """
    Build or rebuild the Qdrant dense vector index for all chunks.
    Ensures safe, idempotent re-indexing by recreating the target collection.
    """
    storage_path.mkdir(parents=True, exist_ok=True)
    client = QdrantClient(path=str(storage_path))

    # Probe embedding dimension
    test_vec = embed_documents_with_retry(embeddings, ["dimension probe"])[0]
    dim = len(test_vec)

    # Recreate collection to prevent duplicate accumulation
    if client.collection_exists(collection_name):
        client.delete_collection(collection_name)

    client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(size=dim, distance=Distance.COSINE),
    )

    points: List[PointStruct] = []
    batch_size = 40  # Stay comfortably within RPM limits

    total_batches = (len(chunks) + batch_size - 1) // batch_size
    for b_idx in range(total_batches):
        start = b_idx * batch_size
        batch_chunks = chunks[start : start + batch_size]
        batch_texts = [c["content"] for c in batch_chunks]

        print(
            f"  [+] Embedding batch {b_idx + 1}/{total_batches} ({len(batch_texts)} texts)..."
        )
        batch_vectors = embed_documents_with_retry(embeddings, batch_texts)

        for chunk, vector in zip(batch_chunks, batch_vectors):
            doc_id = build_deterministic_uuid(chunk["chunk_id"])
            payload = {
                "page_content": chunk["content"],
                "metadata": {
                    "chunk_id": chunk["chunk_id"],
                    "route": chunk["route"],
                    "url": chunk["url"],
                    "page_title": chunk["page_title"],
                    "section_title": chunk["section_title"],
                    "parent_section": chunk.get("parent_section") or "",
                    "selectors": chunk.get("selectors", []),
                    "links": chunk.get("links", []),
                    "source_elements": chunk.get("source_elements", []),
                },
            }
            points.append(PointStruct(id=doc_id, vector=vector, payload=payload))

    # Upsert all points into Qdrant
    client.upsert(collection_name=collection_name, points=points)

    info = client.get_collection(collection_name)
    indexed_count = info.points_count or len(points)
    client.close()

    return indexed_count


def build_bm25_index(
    chunks: List[Dict[str, Any]],
    output_dir: Path = BM25_DIR,
) -> int:
    """
    Build BM25 sparse keyword index using rank-bm25.
    Saves serialized BM25 model and 1:1 aligned chunk lookup metadata.
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    tokenized_corpus = [tokenize_text(c["content"]) for c in chunks]
    bm25 = BM25Okapi(tokenized_corpus)

    # Save BM25 model bundle
    bm25_bundle = {
        "model": bm25,
        "chunk_ids": [c["chunk_id"] for c in chunks],
        "corpus_size": len(chunks),
    }

    bm25_model_file = output_dir / "bm25_model.pkl"
    with open(bm25_model_file, "wb") as f:
        pickle.dump(bm25_bundle, f)

    # Save aligned chunks with all metadata for direct fast lookup
    chunks_file = output_dir / "chunks.json"
    with open(chunks_file, "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=2, ensure_ascii=False)

    return len(chunks)


def save_manifest(
    total_chunks: int,
    routes: List[str],
    embedding_model: str,
    embedding_dim: int,
    collection_name: str,
    manifest_path: Path = MANIFEST_PATH,
) -> None:
    """Save indexing manifest metadata without sensitive credentials."""
    manifest = {
        "total_chunks": total_chunks,
        "routes": routes,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "dense_index": {
            "framework": "langchain_qdrant",
            "vector_store": "qdrant",
            "storage_path": "rag/output/indexes/dense/qdrant",
            "collection_name": collection_name,
            "embedding_provider": "google-genai",
            "embedding_model": embedding_model,
            "embedding_dim": embedding_dim,
            "chunks_indexed": total_chunks,
        },
        "sparse_index": {
            "framework": "rank_bm25",
            "algorithm": "BM25Okapi",
            "storage_path": "rag/output/indexes/bm25",
            "chunks_indexed": total_chunks,
        },
    }

    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)


def main() -> None:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is missing in .env")

    model_name = os.getenv("EMBEDDING_MODEL", "models/gemini-embedding-001")
    collection_name = os.getenv("QDRANT_COLLECTION", "website_chunks")

    print("==================================================")
    print("Starting Hybrid Knowledge Indexing")
    print("==================================================")

    # 1. Load Chunks
    chunks = load_chunks()
    total_chunks = len(chunks)
    unique_routes = sorted(list({c["route"] for c in chunks}))
    print(f"Loaded {total_chunks} chunks across {len(unique_routes)} routes.")

    # 2. Initialize Embeddings
    embeddings = GoogleGenerativeAIEmbeddings(
        model=model_name,
        google_api_key=api_key,
    )

    # 3. Dense Indexing (Qdrant)
    print("\nIndexing dense vectors with Qdrant...")
    dense_indexed_count = build_dense_index(
        chunks=chunks,
        embeddings=embeddings,
        collection_name=collection_name,
        storage_path=DENSE_DIR,
    )
    print(f"  [+] Dense index created: {dense_indexed_count} points in collection '{collection_name}'")

    # 4. Sparse Indexing (BM25)
    print("\nIndexing sparse keywords with BM25...")
    bm25_indexed_count = build_bm25_index(
        chunks=chunks,
        output_dir=BM25_DIR,
    )
    print(f"  [+] BM25 index created: {bm25_indexed_count} chunks indexed")

    # 5. Save Manifest
    save_manifest(
        total_chunks=total_chunks,
        routes=unique_routes,
        embedding_model=model_name,
        embedding_dim=3072,
        collection_name=collection_name,
    )
    print(f"  [+] Index manifest saved to: {MANIFEST_PATH.relative_to(PROJECT_ROOT)}")

    # 6. Display Summary
    print("\n==================================================")
    print("INDEXING SUMMARY")
    print("==================================================")
    print(f"Total chunks: {total_chunks}\n")
    print("Dense index:")
    print(f"  chunks indexed: {dense_indexed_count}")
    print(f"  embedding model: {model_name}\n")
    print("BM25 index:")
    print(f"  chunks indexed: {bm25_indexed_count}\n")
    print("Routes indexed:")
    for route in unique_routes:
        print(f"  ✓ {route}")

    print("\nStatus:")
    dense_status = "SUCCESS" if dense_indexed_count == total_chunks else "FAILED"
    bm25_status = "SUCCESS" if bm25_indexed_count == total_chunks else "FAILED"
    print(f"  Dense indexing: {dense_status}")
    print(f"  BM25 indexing: {bm25_status}")
    print("==================================================")


if __name__ == "__main__":
    main()
