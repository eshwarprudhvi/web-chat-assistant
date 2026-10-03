"""
rag/test_context_builder.py
===========================
Validation and demonstration test suite for ContextBuilder.

Verifies:
1. ContextBuilder accepts retrieval results.
2. Maximum chunk count is respected.
3. Retrieval order is strictly preserved.
4. chunk_id is preserved.
5. route is preserved.
6. url is preserved.
7. section_title is preserved.
8. parent_section is preserved.
9. links are preserved.
10. selectors are preserved.
11. retrieval rank/score are preserved.
12. Empty results do not crash and produce valid empty context.
13. Context output is JSON serializable.
14. Context size limit is respected (drops trailing chunks, no mid-chunk cuts).
15. Original RetrievalResult objects are not mutated.
"""

from __future__ import annotations

import json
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

from rag.context_builder import ContextBuilder, EMPTY_CONTEXT_TEXT
from rag.models import RetrievalResult
from rag.retriever import HybridRetriever


def test_context_builder_unit() -> None:
    print("==================================================")
    print("Running ContextBuilder Unit Tests")
    print("==================================================")

    # Mock sample results for controlled unit testing
    mock_results = [
        RetrievalResult(
            chunk_id=f"chunk_{i:02d}",
            content=f"Content for section {i}. Explains procedure {i}.",
            route="/test/route",
            url=f"http://localhost:3000/test/{i}",
            page_title="Test Page",
            section_title=f"Section {i}",
            parent_section="Parent Guide" if i % 2 == 0 else None,
            selectors=[f"#sec-{i} h2", f"#sec-{i} p"],
            links=[{"text": f"Link {i}", "url": f"/app/test/{i}"}],
            dense_rank=i,
            dense_score=round(1.0 - 0.05 * i, 4),
        )
        for i in range(1, 10)
    ]

    # Test 1 & 2: Max chunk count respected
    builder_3 = ContextBuilder(max_chunks=3)
    ctx_3 = builder_3.build(mock_results, query="test query")
    assert ctx_3.num_sources == 3, f"Expected 3 sources, got {ctx_3.num_sources}"
    assert len(ctx_3.sources) == 3
    print("✓ Test 1 & 2 Passed: ContextBuilder accepts results and respects max_chunks (3/9).")

    # Test 3: Retrieval order preserved
    expected_ids = ["chunk_01", "chunk_02", "chunk_03"]
    actual_ids = [s.chunk_id for s in ctx_3.sources]
    assert actual_ids == expected_ids, f"Order mismatch: {actual_ids} != {expected_ids}"
    print("✓ Test 3 Passed: Exact retrieval ranking order is preserved.")

    # Test 4-11: Full metadata fidelity
    src1 = ctx_3.sources[0]
    assert src1.chunk_id == "chunk_01"
    assert src1.route == "/test/route"
    assert src1.url == "http://localhost:3000/test/1"
    assert src1.page_title == "Test Page"
    assert src1.section_title == "Section 1"
    assert src1.parent_section is None
    assert src1.selectors == ["#sec-1 h2", "#sec-1 p"]
    assert src1.links == [{"text": "Link 1", "url": "/app/test/1"}]
    assert src1.retrieval_rank == 1
    assert src1.retrieval_score == 0.95

    src2 = ctx_3.sources[1]
    assert src2.parent_section == "Parent Guide"
    assert src2.retrieval_rank == 2
    assert src2.retrieval_score == 0.90
    print("✓ Test 4-11 Passed: chunk_id, route, url, section, parent, selectors, links, rank & score preserved.")

    # Test 12: Empty results handling
    builder_default = ContextBuilder()
    empty_ctx = builder_default.build([], query="empty query")
    assert empty_ctx.num_sources == 0
    assert empty_ctx.sources == []
    assert empty_ctx.context_text == EMPTY_CONTEXT_TEXT
    print("✓ Test 12 Passed: Empty retrieval results handle gracefully without crashing.")

    # Test 13: JSON serializable output
    dumped = ctx_3.model_dump()
    serialized = json.dumps(dumped)
    deserialized = json.loads(serialized)
    assert deserialized["num_sources"] == 3
    assert deserialized["query"] == "test query"
    assert "--- SOURCE 1 ---" in deserialized["context_text"]
    print("✓ Test 13 Passed: Context output is fully JSON serializable via model_dump().")

    # Test 14: Context length budget safety (drops trailing chunks, no mid-chunk cut)
    # Estimate block length: each block ~250 chars. Set budget to fit exactly 2 blocks.
    first_two_len = len(builder_3._format_source_boundary(1, ctx_3.sources[0])) + len(
        builder_3._format_source_boundary(2, ctx_3.sources[1])
    ) + 10
    budget_builder = ContextBuilder(max_chunks=5, max_context_chars=first_two_len)
    budget_ctx = budget_builder.build(mock_results, query="budget query")
    assert budget_ctx.num_sources == 2, f"Expected 2 sources within budget, got {budget_ctx.num_sources}"
    assert "--- SOURCE 1 ---" in budget_ctx.context_text
    assert "--- SOURCE 2 ---" in budget_ctx.context_text
    assert "--- SOURCE 3 ---" not in budget_ctx.context_text
    print("✓ Test 14 Passed: Context length budget strictly respected without mid-chunk truncation.")

    # Test 15: Immutability of original RetrievalResult objects
    original_rep = mock_results[0].model_dump()
    _ = budget_builder.build(mock_results)
    assert mock_results[0].model_dump() == original_rep, "Original RetrievalResult was mutated!"
    print("✓ Test 15 Passed: Original RetrievalResult objects remain completely unmutated.")


def demonstrate_live_pipeline() -> None:
    print("\n==================================================")
    print("Live Retrieval → Context Construction Demonstration")
    print("==================================================")

    query = "How do I create a project?"
    print(f"1. Query: \"{query}\"")

    retriever = HybridRetriever()
    builder = ContextBuilder(max_chunks=5)

    try:
        # Step 1: Default Dense Retrieval
        results = retriever.search(query, mode="dense", top_k=5)
        print(f"2. Retrieved chunks: {len(results)} chunks (Mode: DENSE)")

        # Step 2: Context Construction
        context = builder.build(results, query=query)
        print(f"3. Structured Sources Selected: {context.num_sources}\n")

        print("--- Structured Source Metadata ---")
        for s in context.sources:
            parent_info = f" (Parent: {s.parent_section})" if s.parent_section else ""
            print(f"  • Rank {s.retrieval_rank} | {s.chunk_id}")
            print(f"    Route: {s.route} | Section: {s.section_title}{parent_info}")
            print(f"    Selectors: {len(s.selectors)} | Links: {len(s.links)}")

        print("\n4. Final Formatted LLM-Ready context_text:")
        print("--------------------------------------------------")
        print(context.context_text)
        print("--------------------------------------------------")

        # Verify ground truth chunk is present
        assert any(
            s.chunk_id == "resources_guides__2_creating_projects_and_sprints__04"
            for s in context.sources
        ), "Ground truth chunk must be present in constructed context"
        print("\n✓ Live pipeline verified: Ground truth project creation chunk present and preserved.")

    finally:
        retriever.close()


def main() -> None:
    test_context_builder_unit()
    demonstrate_live_pipeline()
    print("\n==================================================")
    print("ALL CONTEXT BUILDER TESTS PASSED SUCCESSFULLY")
    print("==================================================")


if __name__ == "__main__":
    main()
