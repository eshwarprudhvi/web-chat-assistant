"""
rag/query_rewrite_gate.py
=========================
Deterministic gating component that decides whether conversational query rewriting
should be executed.

Bypasses LLM query rewriting when:
- There is no conversation history (standalone by definition).
- The query is clearly standalone and self-contained.
- The query is empty or whitespace.

Triggers LLM query rewriting when history exists AND:
- The query contains conversational pronouns/references (e.g., 'it', 'that', 'this', 'there', 'they').
- The query uses follow-up phrases (e.g., 'what about', 'how about', 'where do I', 'where can I').
- The query begins with conversational continuation connectors ('and', 'but', 'so', 'also', 'then').
- The query is a short fragment (<= 2 words, e.g., 'Why?', 'Where?', 'Next step?').

Design Principles:
- 100% deterministic (no LLM, no embeddings, no remote API calls, no network I/O).
- Executes in microseconds.
- Avoids aggressive matching (e.g. handles existential "is there a ...").
"""

from __future__ import annotations

import re
from typing import ClassVar, List, Pattern, Set


class QueryRewriteGate:
    """
    Lightweight, deterministic gate for conditional query rewriting.
    Decides whether an incoming query requires LLM reformulation based on
    conversation history availability and semantic structural signals.
    """

    # Conversational pronouns and contextual references
    CONVERSATIONAL_WORDS: ClassVar[Set[str]] = {
        "it",
        "its",
        "that",
        "this",
        "these",
        "those",
        "they",
        "them",
        "their",
        "theirs",
        "there",
        "earlier",
        "above",
        "again",
        "previous",
        "previously",
        "former",
        "latter",
        "same",
    }

    # Common follow-up phrases checked case-insensitively with word boundaries
    FOLLOW_UP_PHRASES: ClassVar[List[str]] = [
        "what about",
        "how about",
        "where do i",
        "where can i",
        "what about that",
        "how do i do that",
        "tell me more",
        "can you elaborate",
        "what else",
        "why is that",
        "how come",
        "which one",
        "which ones",
    ]

    # Precompiled regex patterns for speed and token-boundary safety
    _WORD_PATTERN: ClassVar[Pattern[str]] = re.compile(r"\b[a-zA-Z0-9_-]+\b")

    # Matches conversational reference words as discrete tokens
    _CONVERSATIONAL_WORDS_PATTERN: ClassVar[Pattern[str]] = re.compile(
        r"\b(" + "|".join(CONVERSATIONAL_WORDS) + r")\b",
        re.IGNORECASE,
    )

    # Existential 'there' pattern: 'is there', 'are there', 'was there', 'were there'
    # Used to prevent 'there' in existential questions (e.g. 'Is there a free trial?')
    # from falsely triggering rewriting when no other reference words exist.
    _EXISTENTIAL_THERE_PATTERN: ClassVar[Pattern[str]] = re.compile(
        r"\b(?:is|are|was|were|will\s+there\s+be)\s+there\b",
        re.IGNORECASE,
    )

    # Conversational sentence continuation conjunctions at query start
    _CONTINUATION_START_PATTERN: ClassVar[Pattern[str]] = re.compile(
        r"^(?:and|also|but|so|then)\b",
        re.IGNORECASE,
    )

    def should_rewrite(self, query: str, has_history: bool) -> bool:
        """
        Determines whether the query should be sent to the QueryRewriter.

        Parameters
        ----------
        query : str
            The raw user query string.
        has_history : bool
            True if there is previous conversational context in SQLite.

        Returns
        -------
        bool
            True if query rewriting is needed, False if rewriting should be skipped.
        """
        # Rule 1: No history -> never rewrite (standalone by definition)
        if not has_history:
            return False

        # Rule 2: Blank or whitespace query -> do not rewrite
        cleaned = query.strip()
        if not cleaned:
            return False

        # Extract discrete alphanumeric words
        words = self._WORD_PATTERN.findall(cleaned)
        if not words:
            return False

        # Rule 3: Very short conversational/fragment-like queries (<= 2 words)
        # e.g., "Why?", "Where?", "How?", "Next step?", "Cost?", "Pricing?"
        if len(words) <= 2:
            return True

        # Rule 4: Query begins with a continuation conjunction (e.g. "And for Pro?", "Also how much?")
        if self._CONTINUATION_START_PATTERN.search(cleaned):
            return True

        # Rule 5: Follow-up phrases (e.g. "what about", "how about", "where do I", "where can I")
        cleaned_lower = cleaned.lower()
        for phrase in self.FOLLOW_UP_PHRASES:
            pattern = r"\b" + re.escape(phrase) + r"\b"
            if re.search(pattern, cleaned_lower):
                return True

        # Rule 6: Obvious conversational references (pronouns, locatives, references)
        matches = [m.lower() for m in self._CONVERSATIONAL_WORDS_PATTERN.findall(cleaned)]
        if matches:
            # Special case for 'there': if the ONLY match is 'there', check if it's existential
            # e.g., "Is there a free trial?" -> existential, self-contained standalone question
            if set(matches) == {"there"} and self._EXISTENTIAL_THERE_PATTERN.search(cleaned):
                return False
            return True

        # Rule 7: If query is clearly standalone and self-contained, skip rewriting
        return False
