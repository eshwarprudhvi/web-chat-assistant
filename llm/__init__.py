"""
llm
===
LLM Gateway and Provider Abstraction Layer for WorkFlowHub.
Supports Gemini (production default) and Groq (secondary) with deterministic routing,
bounded exponential backoff retries, and secondary provider fallback.
"""

from llm.base import LLMProvider
from llm.exceptions import (
    ConfigurationError,
    LLMGatewayError,
    PermanentProviderError,
    RateLimitExceededError,
    RetryableProviderError,
    UnsupportedCapabilityError,
    classify_error,
    sanitize_error_message,
)
from llm.cache import (
    BaseLLMCache,
    CacheConfig,
    CachedResponse,
    InMemoryTTLCache,
    generate_cache_key,
)
from llm.gateway import LLMGateway
from llm.gemini import DEFAULT_GEMINI_MODEL, GeminiProvider
from llm.groq import DEFAULT_GROQ_MODEL, GroqProvider
from llm.rate_limiter import (
    BaseRateLimiter,
    InMemorySlidingWindowRateLimiter,
    RateLimiterConfig,
    RateLimitResult,
)
from llm.retry import RetryConfig, calculate_backoff, extract_retry_after
from llm.router import DEFAULT_PROVIDER, LLMRouter, RouteDecision, SUPPORTED_PROVIDERS
from llm.types import ExecutionMetadata, LLMResponse, LLMStreamChunk, TokenUsage, extract_token_usage

__all__ = [
    "LLMProvider",
    "GeminiProvider",
    "DEFAULT_GEMINI_MODEL",
    "GroqProvider",
    "DEFAULT_GROQ_MODEL",
    "LLMRouter",
    "RouteDecision",
    "LLMGateway",
    "DEFAULT_PROVIDER",
    "SUPPORTED_PROVIDERS",
    "LLMResponse",
    "LLMStreamChunk",
    "TokenUsage",
    "ExecutionMetadata",
    "extract_token_usage",
    "RetryConfig",
    "calculate_backoff",
    "extract_retry_after",
    "RateLimiterConfig",
    "RateLimitResult",
    "BaseRateLimiter",
    "InMemorySlidingWindowRateLimiter",
    "BaseLLMCache",
    "InMemoryTTLCache",
    "CacheConfig",
    "CachedResponse",
    "generate_cache_key",
    "LLMGatewayError",
    "RateLimitExceededError",
    "RetryableProviderError",
    "PermanentProviderError",
    "ConfigurationError",
    "UnsupportedCapabilityError",
    "classify_error",
    "sanitize_error_message",
]
