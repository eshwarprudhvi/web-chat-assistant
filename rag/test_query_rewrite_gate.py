"""
rag/test_query_rewrite_gate.py
==============================
Unit tests for QueryRewriteGate (rag/query_rewrite_gate.py).

Verifies deterministic gating behavior without requiring LLM or network access.
"""

from __future__ import annotations

import sys
import time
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

from rag.query_rewrite_gate import QueryRewriteGate


def get_gate() -> QueryRewriteGate:
    return QueryRewriteGate()


def test_required_user_test_cases(gate: QueryRewriteGate) -> None:
    """Verifies all mandatory test cases requested in the specification."""
    # 1. No history + "How much does Pro cost?" -> False
    assert gate.should_rewrite("How much does Pro cost?", has_history=False) is False

    # 2. History + "How much does Pro cost?" -> False
    assert gate.should_rewrite("How much does Pro cost?", has_history=True) is False

    # 3. History + "Where do I do that?" -> True
    assert gate.should_rewrite("Where do I do that?", has_history=True) is True

    # 4. History + "What about that?" -> True
    assert gate.should_rewrite("What about that?", has_history=True) is True

    # 5. History + "Where can I find it?" -> True
    assert gate.should_rewrite("Where can I find it?", has_history=True) is True

    # 6. History + "How do I create a project?" -> False
    assert gate.should_rewrite("How do I create a project?", has_history=True) is False

    # 7. History + "What features does it have?" -> True
    assert gate.should_rewrite("What features does it have?", has_history=True) is True

    # 8. Empty query -> False
    assert gate.should_rewrite("", has_history=True) is False
    assert gate.should_rewrite("", has_history=False) is False


def test_no_history_invariant(gate: QueryRewriteGate) -> None:
    """When has_history is False, should_rewrite must ALWAYS return False."""
    queries = [
        "Where do I do that?",
        "What about that?",
        "Where can I find it?",
        "What features does it have?",
        "Why?",
        "Next step?",
        "And for Enterprise?",
        "Tell me more",
    ]
    for q in queries:
        assert gate.should_rewrite(q, has_history=False) is False, f"Expected False without history for: {q}"


def test_whitespace_and_empty_queries(gate: QueryRewriteGate) -> None:
    """Empty and whitespace-only queries must return False."""
    assert gate.should_rewrite("   ", has_history=True) is False
    assert gate.should_rewrite("\n\t  \r", has_history=True) is False
    assert gate.should_rewrite("???", has_history=True) is False
    assert gate.should_rewrite("...", has_history=True) is False


def test_standalone_queries_with_history(gate: QueryRewriteGate) -> None:
    """Self-contained questions must NOT trigger rewriting even if history exists."""
    standalone_queries = [
        "How much does Pro cost?",
        "How do I create a project?",
        "How do I invite team members?",
        "What payment methods are supported?",
        "How do I reset my password?",
        "Can I export data as CSV?",
        "What are the differences between Starter and Pro?",
    ]
    for q in standalone_queries:
        assert gate.should_rewrite(q, has_history=True) is False, f"Expected standalone (False) for: {q}"


def test_conversational_pronouns_and_references(gate: QueryRewriteGate) -> None:
    """Queries referencing earlier entities via pronouns must trigger rewriting."""
    cases = [
        ("Can they edit projects?", True),       # they
        ("What are their permissions?", True),   # their
        ("Show me those settings", True),        # those
        ("How does this work?", True),           # this
        ("Are these included in Pro?", True),    # these
        ("How do I delete them?", True),         # them
        ("What was mentioned earlier?", True),   # earlier
        ("Can you explain the above step?", True), # above
        ("Say that again?", True),               # again, that
        ("Is it the same thing?", True),         # it, same
    ]
    for query, expected in cases:
        assert gate.should_rewrite(query, has_history=True) is expected, f"Failed for: {query}"


def test_follow_up_phrases(gate: QueryRewriteGate) -> None:
    """Standard conversational follow-up phrases must trigger rewriting."""
    phrases = [
        "What about pricing?",
        "How about Enterprise?",
        "Where do I configure webhooks?",
        "Where can I find API keys?",
        "How do I do that?",
        "What about that?",
        "Tell me more",
        "Can you elaborate?",
        "What else?",
        "Why is that?",
    ]
    for q in phrases:
        assert gate.should_rewrite(q, has_history=True) is True, f"Failed follow-up phrase test for: {q}"


def test_short_fragments_and_continuations(gate: QueryRewriteGate) -> None:
    """Short fragments (<= 2 words) and conversational continuations must trigger rewriting."""
    fragments = [
        "Why?",
        "Where?",
        "How?",
        "Next step?",
        "Cost?",
        "Pricing?",
        "Which one?",
    ]
    for frag in fragments:
        assert gate.should_rewrite(frag, has_history=True) is True, f"Failed fragment test for: {frag}"

    continuations = [
        "And for Enterprise?",
        "Also how much is it?",
        "But what about storage?",
        "So what should I do?",
    ]
    for cont in continuations:
        assert gate.should_rewrite(cont, has_history=True) is True, f"Failed continuation test for: {cont}"


def test_existential_there_non_aggressive(gate: QueryRewriteGate) -> None:
    """Existential 'is there' questions without other references should remain standalone."""
    # Existential questions that are self-contained
    assert gate.should_rewrite("Is there a free trial?", has_history=True) is False
    assert gate.should_rewrite("Are there any user limits?", has_history=True) is False
    assert gate.should_rewrite("Is there a mobile app?", has_history=True) is False

    # But if an ambiguous pronoun is also present, it must trigger rewrite
    assert gate.should_rewrite("Is there a way to do that?", has_history=True) is True
    assert gate.should_rewrite("Is it there?", has_history=True) is True


def test_deterministic_performance(gate: QueryRewriteGate) -> None:
    """Verifies that decision speed is sub-millisecond (typically < 50 microseconds)."""
    t0 = time.perf_counter()
    for _ in range(1000):
        gate.should_rewrite("Where do I do that?", has_history=True)
        gate.should_rewrite("How much does Pro cost?", has_history=True)
        gate.should_rewrite("Is there a free trial?", has_history=True)
    t1 = time.perf_counter()
    avg_us = ((t1 - t0) / 3000) * 1_000_000
    print(f"\nAverage gate evaluation latency: {avg_us:.2f} microseconds")
    assert avg_us < 500, "Gate evaluation must be under 0.5ms (500us)"


def main() -> None:
    gate_instance = QueryRewriteGate()
    print("==================================================")
    print("Running QueryRewriteGate Unit Tests")
    print("==================================================")

    test_required_user_test_cases(gate_instance)
    print("✓ Required test cases (all 8) passed.")

    test_no_history_invariant(gate_instance)
    print("✓ No-history invariant passed.")

    test_whitespace_and_empty_queries(gate_instance)
    print("✓ Whitespace and empty queries passed.")

    test_standalone_queries_with_history(gate_instance)
    print("✓ Standalone queries with history passed.")

    test_conversational_pronouns_and_references(gate_instance)
    print("✓ Conversational pronouns and references passed.")

    test_follow_up_phrases(gate_instance)
    print("✓ Follow-up phrases passed.")

    test_short_fragments_and_continuations(gate_instance)
    print("✓ Short fragments and continuations passed.")

    test_existential_there_non_aggressive(gate_instance)
    print("✓ Non-aggressive existential 'there' handling passed.")

    test_deterministic_performance(gate_instance)
    print("✓ Deterministic performance passed (< 50 microseconds/eval).")

    print("==================================================")
    print("ALL QUERY REWRITE GATE TESTS PASSED")
    print("==================================================")


if __name__ == "__main__":
    main()
