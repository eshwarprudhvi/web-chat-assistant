"""
rag/retriever.py
================
Hybrid Retriever combining Dense Semantic Retrieval and Sparse BM25 Retrieval
with configurable retrieval strategies (Dense-default, BM25, and Hybrid RRF).

Architecture Decision:
- Dense retrieval is the DEFAULT production strategy (98% Recall@1, 100% Recall@5).
- BM25 and Hybrid RRF are preserved for experimentation and comparison.

Separation of Concerns:
- rag/chunker.py: creates chunks
- rag/indexer.py: builds indexes
- rag/retriever.py: queries indexes and returns ranked chunks
- future LLM/RAG layer: generates answers from retrieved chunks
"""

from __future__ import annotations

import argparse
import json
import os
import pickle
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

# Ensure UTF-8 output on Windows consoles
if sys.platform == "win32":
    if hasattr(sys.stdout, "reconfigure"):
        getattr(sys.stdout, "reconfigure")(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        getattr(sys.stderr, "reconfigure")(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from qdrant_client import QdrantClient
from rag.models import RetrievalResult

INDEXES_DIR = PROJECT_ROOT / "rag" / "output" / "indexes"
DENSE_DIR = INDEXES_DIR / "dense" / "qdrant"
BM25_DIR = INDEXES_DIR / "bm25"
MANIFEST_PATH = INDEXES_DIR / "manifest.json"

# Load environment variables
load_dotenv(PROJECT_ROOT / ".env")

# Retrieval Hyperparameters (Configurable)
DEFAULT_MODE = "dense"
DEFAULT_BM25_TOP_K = 10
DEFAULT_DENSE_TOP_K = 10
DEFAULT_FINAL_TOP_K = 5
DEFAULT_RRF_K = 60


def tokenize_query(query: str) -> List[str]:
    """Tokenize query string to match the indexing tokenization scheme."""
    return re.findall(r"\w+", query.lower())


class HybridRetriever:
    """
    Production-grade retriever supporting Dense (default), Sparse (BM25),
    and Hybrid (Reciprocal Rank Fusion) search strategies.
    """

    def __init__(
        self,
        dense_dir: Path = DENSE_DIR,
        bm25_dir: Path = BM25_DIR,
        collection_name: Optional[str] = None,
        embedding_model: Optional[str] = None,
        rrf_k: int = DEFAULT_RRF_K,
    ) -> None:
        self.dense_dir = dense_dir
        self.bm25_dir = bm25_dir
        self.rrf_k = rrf_k

        # Read config from manifest if available, fallback to environment
        manifest_data: Dict[str, Any] = {}
        if MANIFEST_PATH.exists():
            with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
                manifest_data = json.load(f)

        self.collection_name = (
            collection_name
            or os.getenv("QDRANT_COLLECTION")
            or manifest_data.get("dense_index", {}).get("collection_name")
            or "chat_assitant"
        )
        self.model_name = (
            embedding_model
            or os.getenv("EMBEDDING_MODEL")
            or manifest_data.get("dense_index", {}).get("embedding_model")
            or "models/gemini-embedding-001"
        )

        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is missing in .env")

        # 1. Initialize Gemini Embeddings
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model=self.model_name,
            google_api_key=api_key,
        )

        # 2. Connect to Local Qdrant Store
        if not self.dense_dir.exists():
            raise FileNotFoundError(f"Qdrant storage not found at: {self.dense_dir}")
        self.qdrant_client = QdrantClient(path=str(self.dense_dir))

        # 3. Load Persisted BM25 Artifacts
        bm25_model_file = self.bm25_dir / "bm25_model.pkl"
        chunks_file = self.bm25_dir / "chunks.json"

        if not bm25_model_file.exists() or not chunks_file.exists():
            raise FileNotFoundError(f"BM25 index files missing in: {self.bm25_dir}")

        with open(bm25_model_file, "rb") as f:
            bm25_data = pickle.load(f)
            self.bm25_model = bm25_data["model"]
            self.chunk_ids = bm25_data["chunk_ids"]

        with open(chunks_file, "r", encoding="utf-8") as f:
            self.chunks_lookup: Dict[str, Dict[str, Any]] = {
                c["chunk_id"]: c for c in json.load(f)
            }

    def close(self) -> None:
        """Close Qdrant client connection cleanly."""
        try:
            self.qdrant_client.close()
        except Exception:
            pass

    def retrieve_bm25(
        self, query: str, top_k: int = DEFAULT_BM25_TOP_K
    ) -> List[RetrievalResult]:
        """
        Execute Sparse BM25 retrieval for query.
        Returns top_k ranked RetrievalResult items.
        """
        tokens = tokenize_query(query)
        if not tokens:
            return []

        scores = self.bm25_model.get_scores(tokens)
        top_indices = sorted(
            range(len(scores)), key=lambda i: scores[i], reverse=True
        )[:top_k]

        results: List[RetrievalResult] = []
        for rank_0, idx in enumerate(top_indices):
            chunk_id = self.chunk_ids[idx]
            raw_chunk = self.chunks_lookup[chunk_id]
            score = float(scores[idx])

            results.append(
                RetrievalResult(
                    chunk_id=chunk_id,
                    content=raw_chunk["content"],
                    route=raw_chunk["route"],
                    url=raw_chunk["url"],
                    page_title=raw_chunk["page_title"],
                    section_title=raw_chunk["section_title"],
                    parent_section=raw_chunk.get("parent_section"),
                    selectors=raw_chunk.get("selectors", []),
                    links=raw_chunk.get("links", []),
                    source_elements=raw_chunk.get("source_elements", []),
                    bm25_rank=rank_0 + 1,
                    bm25_score=score,
                )
            )
        return results

    def retrieve_dense(
        self,
        query: str,
        top_k: int = DEFAULT_DENSE_TOP_K,
        query_vector: Optional[List[float]] = None,
    ) -> List[RetrievalResult]:
        """
        Execute Dense vector retrieval in Qdrant for query.
        Returns top_k ranked RetrievalResult items.
        Does NOT execute BM25.
        """
        if query_vector is None:
            query_vector = self.embeddings.embed_query(query)
        response = self.qdrant_client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=top_k,
        )

        results: List[RetrievalResult] = []
        for rank_0, point in enumerate(response.points):
            payload = point.payload or {}
            metadata = payload.get("metadata") or {}
            chunk_id = metadata.get("chunk_id", str(point.id))
            raw_chunk = self.chunks_lookup.get(chunk_id, metadata)
            score = float(point.score) if point.score is not None else 0.0

            results.append(
                RetrievalResult(
                    chunk_id=chunk_id,
                    content=payload.get("page_content", raw_chunk.get("content", "")),
                    route=raw_chunk.get("route", ""),
                    url=raw_chunk.get("url", ""),
                    page_title=raw_chunk.get("page_title", ""),
                    section_title=raw_chunk.get("section_title", ""),
                    parent_section=raw_chunk.get("parent_section"),
                    selectors=raw_chunk.get("selectors", []),
                    links=raw_chunk.get("links", []),
                    source_elements=raw_chunk.get("source_elements", []),
                    dense_rank=rank_0 + 1,
                    dense_score=score,
                )
            )
        return results

    def retrieve(
        self,
        query: str,
        top_k: int = DEFAULT_FINAL_TOP_K,
        bm25_top_k: int = DEFAULT_BM25_TOP_K,
        dense_top_k: int = DEFAULT_DENSE_TOP_K,
    ) -> List[RetrievalResult]:
        """
        Execute Hybrid Retrieval using Reciprocal Rank Fusion (RRF).
        Preserved for comparison and experimentation.

        Formula:
            RRF_score(d) = sum_{m in {bm25, dense}} 1 / (k + rank_m(d))
        """
        bm25_results = self.retrieve_bm25(query, top_k=bm25_top_k)
        dense_results = self.retrieve_dense(query, top_k=dense_top_k)

        # Map by chunk_id to accumulate RRF scores and record ranks
        fused_data: Dict[str, Dict[str, Any]] = {}

        for r in bm25_results:
            cid = r.chunk_id
            fused_data[cid] = {
                "base_result": r,
                "bm25_rank": r.bm25_rank,
                "dense_rank": None,
                "bm25_score": r.bm25_score,
                "dense_score": None,
                "rrf_score": 1.0 / (self.rrf_k + r.bm25_rank) if r.bm25_rank else 0.0,
            }

        for r in dense_results:
            cid = r.chunk_id
            if cid in fused_data:
                fused_data[cid]["dense_rank"] = r.dense_rank
                fused_data[cid]["dense_score"] = r.dense_score
                fused_data[cid]["rrf_score"] += (
                    1.0 / (self.rrf_k + r.dense_rank) if r.dense_rank else 0.0
                )
            else:
                fused_data[cid] = {
                    "base_result": r,
                    "bm25_rank": None,
                    "dense_rank": r.dense_rank,
                    "bm25_score": None,
                    "dense_score": r.dense_score,
                    "rrf_score": 1.0 / (self.rrf_k + r.dense_rank)
                    if r.dense_rank
                    else 0.0,
                }

        # Sort by RRF score in descending order
        sorted_entries = sorted(
            fused_data.values(), key=lambda x: x["rrf_score"], reverse=True
        )[:top_k]

        final_results: List[RetrievalResult] = []
        for entry in sorted_entries:
            base: RetrievalResult = entry["base_result"]
            final_results.append(
                RetrievalResult(
                    chunk_id=base.chunk_id,
                    content=base.content,
                    route=base.route,
                    url=base.url,
                    page_title=base.page_title,
                    section_title=base.section_title,
                    parent_section=base.parent_section,
                    selectors=base.selectors,
                    links=base.links,
                    source_elements=base.source_elements,
                    bm25_rank=entry["bm25_rank"],
                    dense_rank=entry["dense_rank"],
                    bm25_score=entry["bm25_score"],
                    dense_score=entry["dense_score"],
                    rrf_score=round(entry["rrf_score"], 6),
                )
            )

        return final_results

    def search(
        self,
        query: str,
        mode: str = DEFAULT_MODE,
        top_k: int = DEFAULT_FINAL_TOP_K,
        **kwargs: Any,
    ) -> List[RetrievalResult]:
        """
        Unified retrieval entrypoint supporting explicit strategy selection.

        Modes:
        - 'dense'  (DEFAULT): Queries Qdrant dense vector store directly.
        - 'bm25':   Queries BM25 sparse keyword index directly.
        - 'hybrid': Fuses BM25 and Dense rankings via Reciprocal Rank Fusion (RRF).
        """
        selected_mode = (mode or DEFAULT_MODE).strip().lower()

        if selected_mode == "dense":
            return self.retrieve_dense(query, top_k=top_k, query_vector=kwargs.get("query_vector"))
        elif selected_mode == "bm25":
            return self.retrieve_bm25(query, top_k=top_k)
        elif selected_mode == "hybrid":
            bm25_k = kwargs.get("bm25_top_k", DEFAULT_BM25_TOP_K)
            dense_k = kwargs.get("dense_top_k", DEFAULT_DENSE_TOP_K)
            return self.retrieve(query, top_k=top_k, bm25_top_k=bm25_k, dense_top_k=dense_k)
        else:
            raise ValueError(
                f"Unsupported retrieval mode: '{mode}'. Supported modes: 'dense', 'bm25', 'hybrid'."
            )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="WorkFlowHub Knowledge Retriever (Dense default, BM25, Hybrid RRF)"
    )
    parser.add_argument(
        "query",
        nargs="?",
        default="How do I create a project?",
        help="Query string to retrieve knowledge chunks for",
    )
    parser.add_argument(
        "--mode",
        choices=["dense", "bm25", "hybrid"],
        default=DEFAULT_MODE,
        help=f"Retrieval strategy (default: {DEFAULT_MODE})",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=DEFAULT_FINAL_TOP_K,
        help=f"Number of top chunks to return (default: {DEFAULT_FINAL_TOP_K})",
    )

    args = parser.parse_args()

    print("==================================================")
    print("QUERY")
    print("==================================================")
    print(f"{args.query}\n")

    print("==================================================")
    print(f"RETRIEVAL MODE: {args.mode.upper()}")
    print("==================================================")

    retriever = HybridRetriever()

    try:
        results = retriever.search(args.query, mode=args.mode, top_k=args.top_k)

        for i, res in enumerate(results, 1):
            print(f"{i}. {res.chunk_id}")
            print(f"   route: {res.route}")
            print(f"   section: {res.section_title}")
            if res.parent_section:
                print(f"   parent: {res.parent_section}")

            if args.mode == "dense":
                score_str = f"{res.dense_score:.4f}" if res.dense_score is not None else "N/A"
                print(f"   dense_rank: {res.dense_rank} | score: {score_str}")
            elif args.mode == "bm25":
                score_str = f"{res.bm25_score:.4f}" if res.bm25_score is not None else "N/A"
                print(f"   bm25_rank: {res.bm25_rank} | score: {score_str}")
            elif args.mode == "hybrid":
                bm25_str = str(res.bm25_rank) if res.bm25_rank is not None else "None"
                dense_str = str(res.dense_rank) if res.dense_rank is not None else "None"
                rrf_str = f"{res.rrf_score:.6f}" if res.rrf_score is not None else "N/A"
                print(f"   bm25_rank: {bm25_str} | dense_rank: {dense_str} | rrf_score: {rrf_str}")

            print(f"   selectors: {len(res.selectors)} selector(s) | links: {len(res.links)} link(s)\n")

    finally:
        retriever.close()


if __name__ == "__main__":
    main()
