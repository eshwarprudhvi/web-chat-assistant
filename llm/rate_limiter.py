"""
llm/rate_limiter.py
===================
Application-level Rate Limiting for the LLM Gateway.
Implements an in-memory sliding-window log rate limiter with thread-safe synchronization
and clock-injection support for deterministic unit testing.
"""

from __future__ import annotations

import collections
import logging
import math
import os
import threading
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Callable, Deque, Dict, Optional

logger = logging.getLogger("workflowhub-llm-rate-limiter")

DEFAULT_RATE_LIMIT_REQUESTS = 20
DEFAULT_RATE_LIMIT_WINDOW_SECONDS = 60.0
DEFAULT_RATE_LIMIT_ENABLED = True


@dataclass(frozen=True)
class RateLimiterConfig:
    """Configuration parameters for LLM request rate limiting."""
    requests_limit: int = DEFAULT_RATE_LIMIT_REQUESTS
    window_seconds: float = DEFAULT_RATE_LIMIT_WINDOW_SECONDS
    enabled: bool = DEFAULT_RATE_LIMIT_ENABLED

    @classmethod
    def from_env(cls) -> RateLimiterConfig:
        """Loads rate limiter configuration from environment variables with safe defaults."""
        raw_limit = os.getenv("LLM_RATE_LIMIT_REQUESTS")
        requests_limit = (
            int(raw_limit) if raw_limit and raw_limit.strip().isdigit()
            else DEFAULT_RATE_LIMIT_REQUESTS
        )

        raw_window = os.getenv("LLM_RATE_LIMIT_WINDOW_SECONDS")
        try:
            window_seconds = float(raw_window) if raw_window else DEFAULT_RATE_LIMIT_WINDOW_SECONDS
        except (ValueError, TypeError):
            window_seconds = DEFAULT_RATE_LIMIT_WINDOW_SECONDS

        raw_enabled = os.getenv("LLM_RATE_LIMIT_ENABLED", "true").strip().lower()
        enabled = raw_enabled not in ("false", "0", "no", "off")

        return cls(
            requests_limit=max(1, requests_limit),
            window_seconds=max(0.1, window_seconds),
            enabled=enabled,
        )


@dataclass(frozen=True)
class RateLimitResult:
    """Result of an allow check on a rate limiter."""
    allowed: bool
    limit: int
    remaining: int
    reset_after: float
    retry_after: int
    window_seconds: float


class BaseRateLimiter(ABC):
    """
    Abstract interface for rate limiting implementations.
    Allows easy drop-in replacement with distributed stores (e.g., Redis) in future steps.
    """

    @abstractmethod
    def allow(self, key: str) -> RateLimitResult:
        """
        Checks if a request is permitted for the given key and records the attempt if allowed.
        """
        pass

    @abstractmethod
    def reset(self, key: Optional[str] = None) -> None:
        """
        Resets tracking state for a specific key, or all keys if key is None.
        """
        pass


class InMemorySlidingWindowRateLimiter(BaseRateLimiter):
    """
    Thread-safe in-memory rate limiter using sliding window logs.
    Avoids boundary spike issues of fixed-window counters by tracking timestamp deques.
    """

    def __init__(
        self,
        config: Optional[RateLimiterConfig] = None,
        time_fn: Optional[Callable[[], float]] = None,
    ) -> None:
        self.config = config or RateLimiterConfig.from_env()
        self.time_fn = time_fn or time.time
        self._lock = threading.Lock()
        self._windows: Dict[str, Deque[float]] = collections.defaultdict(collections.deque)

    def allow(self, key: str) -> RateLimitResult:
        """
        Evaluates and records request attempt under concurrency lock.
        Returns RateLimitResult indicating whether the request is allowed.
        """
        if not self.config.enabled:
            return RateLimitResult(
                allowed=True,
                limit=self.config.requests_limit,
                remaining=self.config.requests_limit,
                reset_after=0.0,
                retry_after=0,
                window_seconds=self.config.window_seconds,
            )

        with self._lock:
            now = self.time_fn()
            window_sec = self.config.window_seconds
            limit = self.config.requests_limit
            cutoff = now - window_sec

            deque = self._windows[key]

            # Evict timestamps outside the sliding window
            while deque and deque[0] <= cutoff:
                deque.popleft()

            current_count = len(deque)

            if current_count < limit:
                # Allowed: Record timestamp
                deque.append(now)
                remaining = limit - len(deque)
                oldest = deque[0]
                reset_after = max(0.0, window_sec - (now - oldest))
                return RateLimitResult(
                    allowed=True,
                    limit=limit,
                    remaining=remaining,
                    reset_after=reset_after,
                    retry_after=0,
                    window_seconds=window_sec,
                )
            else:
                # Exceeded: Do not record timestamp
                oldest = deque[0]
                time_until_slot = max(0.0, window_sec - (now - oldest))
                retry_after = max(1, math.ceil(time_until_slot))
                return RateLimitResult(
                    allowed=False,
                    limit=limit,
                    remaining=0,
                    reset_after=time_until_slot,
                    retry_after=retry_after,
                    window_seconds=window_sec,
                )

    def reset(self, key: Optional[str] = None) -> None:
        """Clears sliding window timestamps for test isolation or manual reset."""
        with self._lock:
            if key is None:
                self._windows.clear()
            else:
                self._windows.pop(key, None)
