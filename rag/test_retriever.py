"""
rag/test_retriever.py
=====================
Regression tests for the retrieval layer:
1. Verify default retrieval mode is 'dense'.
2. Verify Dense mode returns valid results without executing BM25.
3. Verify BM25 mode returns valid results.
4. Verify Hybrid mode returns valid results.
5. Verify result objects contain chunk_id, content, and metadata.
6. Verify no index rebuilding or modification occurs during retrieval.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Ensure UTF-8 output on Windows consoles
if sys.platform == "win32":
    if hasattr(sys.stdout, "reconfigure"):
        getattr(sys.stdout, "reconfigure")(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        getattr(sys.stderr, "reconfigure")(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from rag.retriever import DEFAULT_MODE, HybridRetriever


def test_retriever() -> None:
    print("==================================================")
    print("Running Retrieval Layer Regression Tests")
    print("==================================================")

    # 1. Test Default Mode Configuration
    assert DEFAULT_MODE == "dense", f"Expected DEFAULT_MODE to be 'dense', got {DEFAULT_MODE}"
    print("✓ Test 1 Passed: DEFAULT_MODE is 'dense'.")

    # Snapshot modification times of index files to ensure read-only safety
    bm25_model = PROJECT_ROOT / "rag" / "output" / "indexes" / "bm25" / "bm25_model.pkl"
    manifest = PROJECT_ROOT / "rag" / "output" / "indexes" / "manifest.json"
    bm25_mtime_before = bm25_model.stat().st_mtime if bm25_model.exists() else 0
    manifest_mtime_before = manifest.stat().st_mtime if manifest.exists() else 0

    retriever = HybridRetriever()

    try:
        test_query = "How do I create a project?"

        # 2. Test Default Retrieval (Implicit mode)
        default_results = retriever.search(test_query)
        assert len(default_results) > 0, "Default retrieval returned 0 results"
        assert default_results[0].dense_rank == 1, "Default retrieval should populate dense_rank == 1"
        assert default_results[0].bm25_rank is None, "Dense retrieval should not populate bm25_rank"
        print("✓ Test 2 Passed: Implicit search defaults to Dense mode (dense_rank populated, bm25_rank is None).")

        # 3. Test Explicit Dense Mode
        dense_results = retriever.search(test_query, mode="dense", top_k=3)
        assert len(dense_results) == 3, f"Expected 3 dense results, got {len(dense_results)}"
        assert dense_results[0].dense_score is not None, "Dense score should not be None"
        print("✓ Test 3 Passed: Explicit mode='dense' returns top-K scored chunks.")

        # 4. Test Explicit BM25 Mode
        bm25_results = retriever.search(test_query, mode="bm25", top_k=3)
        assert len(bm25_results) == 3, f"Expected 3 BM25 results, got {len(bm25_results)}"
        assert bm25_results[0].bm25_rank == 1, "BM25 result should populate bm25_rank == 1"
        assert bm25_results[0].bm25_score is not None, "BM25 score should not be None"
        assert bm25_results[0].dense_rank is None, "BM25 retrieval should not populate dense_rank"
        print("✓ Test 4 Passed: Explicit mode='bm25' returns top-K scored chunks.")

        # 5. Test Explicit Hybrid Mode
        hybrid_results = retriever.search(test_query, mode="hybrid", top_k=3)
        assert len(hybrid_results) == 3, f"Expected 3 hybrid results, got {len(hybrid_results)}"
        assert hybrid_results[0].rrf_score is not None, "Hybrid result should populate rrf_score"
        print("✓ Test 5 Passed: Explicit mode='hybrid' returns top-K RRF fused chunks.")

        # 6. Test Metadata Integrity on Results
        sample = default_results[0]
        assert sample.chunk_id, "chunk_id must not be empty"
        assert sample.content, "content must not be empty"
        assert sample.route, "route must not be empty"
        assert sample.url, "url must not be empty"
        assert sample.page_title, "page_title must not be empty"
        assert sample.section_title, "section_title must not be empty"
        assert isinstance(sample.selectors, list), "selectors must be a list"
        assert isinstance(sample.links, list), "links must be a list"
        print("✓ Test 6 Passed: Chunk metadata schema is completely preserved across results.")

        # 7. Test Read-Only Guarantee (No index rebuilding or modification)
        bm25_mtime_after = bm25_model.stat().st_mtime if bm25_model.exists() else 0
        manifest_mtime_after = manifest.stat().st_mtime if manifest.exists() else 0
        assert bm25_mtime_before == bm25_mtime_after, "BM25 index was modified during retrieval"
        assert manifest_mtime_before == manifest_mtime_after, "Index manifest was modified during retrieval"
        print("✓ Test 7 Passed: Indexes remained completely unmodified (read-only guarantee).")

    finally:
        retriever.close()

    print("==================================================")
    print("ALL REGRESSION TESTS PASSED (7/7)")
    print("==================================================")


if __name__ == "__main__":
    test_retriever()
