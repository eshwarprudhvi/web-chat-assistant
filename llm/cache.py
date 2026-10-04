"""
llm/cache.py
============
Application-level Response Caching for the LLM Gateway.
Implements an in-memory TTL cache with deterministic SHA-256 cache key generation,
thread-safe synchronization, and clock-injection support for deterministic unit testing.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import threading
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional

logger = logging.getLogger("workflowhub-llm-cache")

DEFAULT_CACHE_ENABLED = True
DEFAULT_CACHE_TTL_SECONDS = 300.0  # 5 minutes
DEFAULT_CACHE_MAX_SIZE = 1000


@dataclass(frozen=True)
class CacheConfig:
    """Configuration parameters for LLM response caching."""
    enabled: bool = DEFAULT_CACHE_ENABLED
    ttl_seconds: float = DEFAULT_CACHE_TTL_SECONDS
    max_size: int = DEFAULT_CACHE_MAX_SIZE

    @classmethod
    def from_env(cls) -> CacheConfig:
        """Loads cache configuration from environment variables with safe defaults."""
        raw_enabled = os.getenv("LLM_CACHE_ENABLED", "true").strip().lower()
        enabled = raw_enabled not in ("false", "0", "no", "off")

        raw_ttl = os.getenv("LLM_CACHE_TTL_SECONDS")
        try:
            ttl_seconds = float(raw_ttl) if raw_ttl else DEFAULT_CACHE_TTL_SECONDS
        except (ValueError, TypeError):
            ttl_seconds = DEFAULT_CACHE_TTL_SECONDS

        raw_max_size = os.getenv("LLM_CACHE_MAX_SIZE")
        try:
            max_size = int(raw_max_size) if raw_max_size else DEFAULT_CACHE_MAX_SIZE
        except (ValueError, TypeError):
            max_size = DEFAULT_CACHE_MAX_SIZE

        return cls(
            enabled=enabled,
            ttl_seconds=max(1.0, ttl_seconds),
            max_size=max(10, max_size),
        )


@dataclass
class CachedResponse:
    """Encapsulates cached application response data."""
    parsed: Any
    raw: str
    provider: str
    model: str
    created_at: float
    expires_at: float
    cache_key: str


def generate_cache_key(
    messages: List[Any],
    provider: str,
    model: str,
    schema_name: Optional[str] = None,
    temperature: float = 0.0,
    extra_context: Optional[str] = None,
) -> str:
    """
    Computes a deterministic cryptographic SHA-256 cache key.
    Accounts for all inputs that can change the generated result:
    - prompt messages (system instructions, user query, conversation history, RAG context)
    - provider name (Gemini vs Groq isolation)
    - model name
    - response schema name / structure
    - temperature and generation parameters
    """
    serialized_messages: List[Dict[str, str]] = []
    for msg in messages:
        if hasattr(msg, "type") and hasattr(msg, "content"):
            role = getattr(msg, "type", "unknown")
            content = str(getattr(msg, "content", ""))
            serialized_messages.append({"role": role, "content": content})
        elif isinstance(msg, dict):
            serialized_messages.append({
                "role": str(msg.get("role", msg.get("type", "unknown"))),
                "content": str(msg.get("content", "")),
            })
        elif isinstance(msg, tuple) and len(msg) == 2:
            serialized_messages.append({"role": str(msg[0]), "content": str(msg[1])})
        else:
            serialized_messages.append({"role": "raw", "content": str(msg)})

    payload = {
        "messages": serialized_messages,
        "provider": provider.strip().lower(),
        "model": model.strip().lower(),
        "schema": schema_name or "none",
        "temperature": round(temperature, 4),
        "extra_context": extra_context or "",
    }

    # Deterministic JSON canonicalization with sorted keys
    canonical_str = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    key_hash = hashlib.sha256(canonical_str.encode("utf-8")).hexdigest()
    return f"llm_cache:{key_hash}"


class BaseLLMCache(ABC):
    """
    Abstract interface for response cache implementations.
    Allows easy replacement with distributed backends (e.g. Redis) in future steps.
    """

    @abstractmethod
    def get(self, key: str) -> Optional[CachedResponse]:
        """Retrieves cached response if present and not expired."""
        pass

    @abstractmethod
    def set(self, key: str, value: CachedResponse, ttl: Optional[float] = None) -> None:
        """Stores response in cache with specified or default TTL."""
        pass

    @abstractmethod
    def invalidate(self, key: Optional[str] = None) -> None:
        """Invalidates a specific key or clears entire cache if key is None."""
        pass


class InMemoryTTLCache(BaseLLMCache):
    """
    Thread-safe in-memory cache with sliding TTL expiration and maximum capacity eviction.
    """

    def __init__(
        self,
        config: Optional[CacheConfig] = None,
        time_fn: Optional[Callable[[], float]] = None,
    ) -> None:
        self.config = config or CacheConfig.from_env()
        self.time_fn = time_fn or time.time
        self._lock = threading.Lock()
        self._store: Dict[str, CachedResponse] = {}

    def get(self, key: str) -> Optional[CachedResponse]:
        """
        Retrieves cached response if valid and unexpired.
        Returns None on miss, expiry, or if caching is disabled.
        """
        if not self.config.enabled:
            return None

        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return None

            now = self.time_fn()
            if now >= entry.expires_at:
                # Expired entry behaves as a cache miss
                del self._store[key]
                return None

            return entry

    def set(self, key: str, value: CachedResponse, ttl: Optional[float] = None) -> None:
        """
        Stores response in cache with TTL. Evicts expired or oldest entries if capacity is reached.
        """
        if not self.config.enabled:
            return

        with self._lock:
            now = self.time_fn()
            effective_ttl = ttl if ttl is not None else self.config.ttl_seconds
            value.expires_at = now + effective_ttl

            # Enforce max size limit: evict expired items first, then oldest if still full
            if len(self._store) >= self.config.max_size and key not in self._store:
                self._evict_expired_or_oldest(now)

            self._store[key] = value

    def _evict_expired_or_oldest(self, now: float) -> None:
        """Evicts expired items; if none expired, evicts the oldest entry."""
        expired_keys = [k for k, v in self._store.items() if now >= v.expires_at]
        for k in expired_keys:
            del self._store[k]

        if len(self._store) >= self.config.max_size:
            # Evict oldest created entry
            oldest_key = min(self._store.keys(), key=lambda k: self._store[k].created_at)
            del self._store[oldest_key]

    def invalidate(self, key: Optional[str] = None) -> None:
        """Removes a specific cache key or clears all cache entries."""
        with self._lock:
            if key is None:
                self._store.clear()
            else:
                self._store.pop(key, None)
