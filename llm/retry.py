"""
llm/retry.py
============
Bounded exponential backoff and retry policy for LLM Gateway.
Supports configurable retry counts, base delay, max delay, and Retry-After headers.
"""

from __future__ import annotations

import asyncio
import os
import re
import time
from dataclasses import dataclass
from typing import Any, Awaitable, Callable, Optional

RETRY_AFTER_PATTERN = re.compile(r"retry[-_\s]after[:\s]+(\d+(?:\.\d+)?)", re.IGNORECASE)


@dataclass
class RetryConfig:
    """Configuration for exponential backoff and retries."""
    max_retries: int = 2
    base_delay: float = 0.5
    max_delay: float = 8.0
    sleep_fn: Any = time.sleep
    async_sleep_fn: Any = asyncio.sleep

    @classmethod
    def from_env(
        cls,
        max_retries: Optional[int] = None,
        base_delay: Optional[float] = None,
        max_delay: Optional[float] = None,
    ) -> RetryConfig:
        """Instantiates RetryConfig from environment variables with defaults."""
        env_max_retries = int(os.getenv("LLM_MAX_RETRIES", "2"))
        env_base_delay = float(os.getenv("LLM_RETRY_BASE_DELAY", "0.5"))
        env_max_delay = float(os.getenv("LLM_RETRY_MAX_DELAY", "8.0"))

        return cls(
            max_retries=max_retries if max_retries is not None else env_max_retries,
            base_delay=base_delay if base_delay is not None else env_base_delay,
            max_delay=max_delay if max_delay is not None else env_max_delay,
        )


def extract_retry_after(exc: Exception) -> Optional[float]:
    """Extracts Retry-After value in seconds if provided by the provider."""
    # Check headers attribute (e.g., in httpx / requests)
    headers = getattr(exc, "headers", None) or getattr(getattr(exc, "response", None), "headers", None)
    if headers and hasattr(headers, "get"):
        val = headers.get("retry-after") or headers.get("Retry-After")
        if val:
            try:
                return max(0.0, float(val))
            except (ValueError, TypeError):
                pass

    # Check attribute directly
    direct = getattr(exc, "retry_after", None)
    if direct is not None:
        try:
            return max(0.0, float(direct))
        except (ValueError, TypeError):
            pass

    # Regex search in error message
    match = RETRY_AFTER_PATTERN.search(str(exc))
    if match:
        try:
            return max(0.0, float(match.group(1)))
        except (ValueError, TypeError):
            pass

    return None


def calculate_backoff(attempt: int, config: RetryConfig, retry_after: Optional[float] = None) -> float:
    """
    Calculates bounded exponential backoff delay for the given retry attempt index (0-indexed).
    Respects provider Retry-After header when present.
    """
    if retry_after is not None and retry_after > 0:
        return min(retry_after, config.max_delay)

    delay = config.base_delay * (2 ** attempt)
    return min(delay, config.max_delay)
