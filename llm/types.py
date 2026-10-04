"""
llm/types.py
============
Data classes and types for LLM provider outputs and token usage.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Generic, Optional, TypeVar

T = TypeVar("T")


@dataclass
class TokenUsage:
    """Token usage metrics captured from LLM execution."""
    input_tokens: Optional[int] = None
    output_tokens: Optional[int] = None
    total_tokens: Optional[int] = None


@dataclass
class ExecutionMetadata:
    """Internal safe metadata tracking provider attempts, retries, fallback, and caching."""
    provider: str
    model: str
    attempts: int = 1
    retries: int = 0
    fallback_used: bool = False
    fallback_provider: Optional[str] = None
    errors_encountered: list[str] = field(default_factory=list)
    cache_hit: bool = False
    cache_key: Optional[str] = None


@dataclass
class LLMResponse(Generic[T]):
    """Structured or raw response from an LLM provider."""
    parsed: Optional[T] = None
    raw_content: Optional[str] = None
    usage: TokenUsage = field(default_factory=TokenUsage)
    raw: Any = None
    execution_metadata: Optional[ExecutionMetadata] = None


@dataclass
class LLMStreamChunk:
    """A streaming text chunk with optional incremental token usage."""
    text: str = ""
    usage: Optional[TokenUsage] = None

    @property
    def content(self) -> str:
        """Compatibility property mapping content to text."""
        return self.text

    @property
    def usage_metadata(self) -> Optional[dict]:
        """Compatibility property returning dict of token usage."""
        if self.usage is None:
            return None
        return {
            "input_tokens": self.usage.input_tokens,
            "output_tokens": self.usage.output_tokens,
            "total_tokens": self.usage.total_tokens,
        }


def extract_token_usage(msg: Any) -> TokenUsage:
    """
    Extracts token usage metadata from LangChain messages or chunks.
    Compatible with Google Gemini and Groq usage representations.
    """
    if msg is None:
        return TokenUsage()

    # Check top-level usage_metadata (standard in LangChain 0.2+)
    usage = getattr(msg, "usage_metadata", None)
    if isinstance(usage, dict):
        return TokenUsage(
            input_tokens=usage.get("input_tokens"),
            output_tokens=usage.get("output_tokens"),
            total_tokens=usage.get("total_tokens"),
        )

    # Check response_metadata (provider-specific fallback)
    resp_meta = getattr(msg, "response_metadata", None)
    if isinstance(resp_meta, dict):
        u = resp_meta.get("usage_metadata") or resp_meta.get("token_usage")
        if isinstance(u, dict):
            inp = u.get("prompt_token_count") or u.get("prompt_tokens") or u.get("input_tokens")
            out = u.get("candidates_token_count") or u.get("completion_tokens") or u.get("output_tokens")
            tot = u.get("total_token_count") or u.get("total_tokens")
            return TokenUsage(input_tokens=inp, output_tokens=out, total_tokens=tot)

    return TokenUsage()
