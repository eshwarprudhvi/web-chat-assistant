"""
rag/context_builder.py
======================
Context Construction Layer for the WorkFlowHub AI Assistant.

Converts raw retrieval results into structured, boundary-delimited,
LLM-ready context packages.

Separation of Concerns:
- rag/retriever.py:       "Which chunks are relevant?"
- rag/context_builder.py: "How do I package those chunks for the LLM?"
- future generator.py:    "How should the LLM answer?"
"""

from __future__ import annotations

import json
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

from rag.models import BuiltContext, ContextSource, RetrievalResult

DEFAULT_MAX_CHUNKS = 5
DEFAULT_MAX_CONTEXT_CHARS = 8000
EMPTY_CONTEXT_TEXT = "No relevant website context was retrieved."


class ContextBuilder:
    """
    Constructs structured, LLM-ready context from retrieved knowledge chunks.
    Ensures boundary clarity, retrieval order fidelity, navigation data preservation,
    and strict character length budgets without mid-chunk truncation.
    """

    def __init__(
        self,
        max_chunks: int = DEFAULT_MAX_CHUNKS,
        max_context_chars: int = DEFAULT_MAX_CONTEXT_CHARS,
    ) -> None:
        self.max_chunks = max_chunks
        self.max_context_chars = max_context_chars

    @staticmethod
    def _extract_rank_and_score(
        res: RetrievalResult, fallback_rank: int
    ) -> tuple[int, Optional[float]]:
        """Extract primary rank and score based on retrieval modality."""
        if res.dense_rank is not None:
            return res.dense_rank, res.dense_score
        elif res.rrf_score is not None:
            return fallback_rank, res.rrf_score
        elif res.bm25_rank is not None:
            return res.bm25_rank, res.bm25_score
        return fallback_rank, None

    @staticmethod
    def _format_source_boundary(source_idx: int, src: ContextSource) -> str:
        """Deterministic boundary formatting for LLM consumption."""
        lines = [
            f"--- SOURCE {source_idx} ---",
            f"chunk_id: {src.chunk_id}",
            f"route: {src.route}",
            f"url: {src.url}",
            f"page_title: {src.page_title}",
            f"section_title: {src.section_title}",
        ]
        if src.parent_section:
            lines.append(f"parent_section: {src.parent_section}")

        if src.retrieval_rank is not None:
            score_str = f"{src.retrieval_score:.4f}" if src.retrieval_score is not None else "N/A"
            lines.append(f"retrieval_rank: {src.retrieval_rank} (score: {score_str})")

        # Include navigation links if present
        if src.links:
            links_str = json.dumps(src.links, ensure_ascii=False)
            lines.append(f"links: {links_str}")

        # Include source CSS selectors for downstream navigation highlighting
        if src.selectors:
            selectors_str = json.dumps(src.selectors, ensure_ascii=False)
            lines.append(f"selectors: {selectors_str}")

        lines.append("content:")
        # Sanitize boundary breakout sequences in untrusted content
        clean_content = (
            src.content.strip()
            .replace("</untrusted_website_context>", "&lt;/untrusted_website_context&gt;")
            .replace("<untrusted_website_context>", "&lt;untrusted_website_context&gt;")
            .replace("</context>", "&lt;/context&gt;")
        )
        lines.append(clean_content)
        return "\n".join(lines)

    def build(
        self,
        results: List[RetrievalResult],
        query: str = "",
    ) -> BuiltContext:
        """
        Build structured context from retrieved chunks.

        Guarantees:
        1. Retrieval order is strictly preserved.
        2. Non-mutating: original RetrievalResult objects remain untouched.
        3. Configurable max_chunks limit is respected.
        4. Configurable max_context_chars budget is respected by dropping trailing chunks
           rather than truncating chunks midway.
        5. Handles empty input gracefully with EMPTY_CONTEXT_TEXT.
        """
        # Handle empty results gracefully
        if not results:
            return BuiltContext(
                query=query,
                num_sources=0,
                sources=[],
                context_text=EMPTY_CONTEXT_TEXT,
            )

        candidate_results = results[: self.max_chunks]
        selected_sources: List[ContextSource] = []
        formatted_blocks: List[str] = []
        current_chars = 0

        for idx, res in enumerate(candidate_results, 1):
            rank, score = self._extract_rank_and_score(res, idx)

            source = ContextSource(
                chunk_id=res.chunk_id,
                route=res.route,
                url=res.url,
                page_title=res.page_title,
                section_title=res.section_title,
                parent_section=res.parent_section,
                content=res.content,
                links=list(res.links),
                selectors=list(res.selectors),
                retrieval_rank=rank,
                retrieval_score=score,
            )

            block = self._format_source_boundary(idx, source)
            block_len = len(block) + (2 if formatted_blocks else 0)  # account for separator

            # If adding this chunk exceeds character budget, stop adding additional chunks
            if formatted_blocks and (current_chars + block_len > self.max_context_chars):
                break

            formatted_blocks.append(block)
            selected_sources.append(source)
            current_chars += block_len

        context_text = "\n\n".join(formatted_blocks)

        return BuiltContext(
            query=query,
            num_sources=len(selected_sources),
            sources=selected_sources,
            context_text=context_text,
        )


def main() -> None:
    """CLI demonstration using default Dense retrieval."""
    from rag.retriever import HybridRetriever

    query = sys.argv[1] if len(sys.argv) > 1 else "How do I create a project?"

    print("==================================================")
    print("QUERY")
    print("==================================================")
    print(f"{query}\n")

    retriever = HybridRetriever()
    builder = ContextBuilder(max_chunks=5)

    try:
        results = retriever.search(query, mode="dense", top_k=5)
        context = builder.build(results, query=query)

        print("==================================================")
        print(f"BUILT CONTEXT ({context.num_sources} sources selected)")
        print("==================================================")
        print(context.context_text)

        print("\n==================================================")
        print("SERIALIZABLE DICTIONARY PREVIEW")
        print("==================================================")
        payload = context.model_dump()
        print(json.dumps({
            "query": payload["query"],
            "num_sources": payload["num_sources"],
            "sources_summary": [
                {"chunk_id": s["chunk_id"], "route": s["route"], "section": s["section_title"]}
                for s in payload["sources"]
            ]
        }, indent=2))

    finally:
        retriever.close()


if __name__ == "__main__":
    main()
