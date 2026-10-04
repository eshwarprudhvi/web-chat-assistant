"""
llm/gateway.py
==============
Central LLM Gateway coordinating rate limiting, response caching, model routing,
bounded exponential backoff retries, and secondary provider fallback.
Decouples application components from specific LLM SDK implementations.
"""

from __future__ import annotations

import logging
import time
from typing import Any, AsyncIterator, Iterator, List, Optional, Tuple, Type, TypeVar, cast

from pydantic import BaseModel

from llm.base import LLMProvider
from llm.cache import BaseLLMCache, CachedResponse, InMemoryTTLCache, generate_cache_key
from llm.exceptions import (
    ConfigurationError,
    LLMGatewayError,
    PermanentProviderError,
    RateLimitExceededError,
    RetryableProviderError,
    classify_error,
)
from llm.rate_limiter import BaseRateLimiter, InMemorySlidingWindowRateLimiter, RateLimitResult
from llm.retry import RetryConfig, calculate_backoff, extract_retry_after
from llm.router import DEFAULT_PROVIDER, LLMRouter, RouteDecision, SUPPORTED_PROVIDERS
from llm.types import ExecutionMetadata, LLMResponse, LLMStreamChunk

logger = logging.getLogger("workflowhub-llm-gateway")

T = TypeVar("T", bound=BaseModel)


class LLMGateway:
    """
    Central LLM Gateway coordinating:
    1. Rate Limiting (request-rate protection per client/conversation)
    2. Response Caching (exact match deterministic caching with TTL)
    3. Model Routing (primary Gemini vs secondary Groq)
    4. Bounded Retries with Exponential Backoff
    5. Automatic Fallback Provider Recovery
    """

    def __init__(
        self,
        default_provider: Optional[str] = None,
        fallback_provider: Optional[str] = None,
        router: Optional[LLMRouter] = None,
        retry_config: Optional[RetryConfig] = None,
        rate_limiter: Optional[BaseRateLimiter] = None,
        cache: Optional[BaseLLMCache] = None,
        provider: Optional[LLMProvider] = None,
        fallback_provider_instance: Optional[LLMProvider] = None,
        model_name: Optional[str] = None,
        api_key: Optional[str] = None,
        temperature: float = 0.0,
    ) -> None:
        self.router = router or LLMRouter(
            configured_provider=default_provider,
            configured_fallback=fallback_provider,
        )
        self.retry_config = retry_config or RetryConfig.from_env()
        self.rate_limiter: Optional[BaseRateLimiter] = (
            rate_limiter if rate_limiter is not None else InMemorySlidingWindowRateLimiter()
        )
        self.cache: Optional[BaseLLMCache] = (
            cache if cache is not None else InMemoryTTLCache()
        )
        self._injected_provider = provider
        self._injected_fallback = fallback_provider_instance
        self._model_name = model_name
        self._api_key = api_key
        self._temperature = temperature
        self._active_provider: Optional[LLMProvider] = provider
        self._active_fallback: Optional[LLMProvider] = fallback_provider_instance

    @classmethod
    def from_env(
        cls,
        provider_name: Optional[str] = None,
        fallback_provider: Optional[str] = None,
        model_name: Optional[str] = None,
        api_key: Optional[str] = None,
        temperature: float = 0.0,
        retry_config: Optional[RetryConfig] = None,
        rate_limiter: Optional[BaseRateLimiter] = None,
        cache: Optional[BaseLLMCache] = None,
    ) -> LLMGateway:
        """Instantiates LLMGateway using environment configuration and optional overrides."""
        return cls(
            default_provider=provider_name,
            fallback_provider=fallback_provider,
            model_name=model_name,
            api_key=api_key,
            temperature=temperature,
            retry_config=retry_config or RetryConfig.from_env(),
            rate_limiter=rate_limiter if rate_limiter is not None else InMemorySlidingWindowRateLimiter(),
            cache=cache if cache is not None else InMemoryTTLCache(),
        )

    # ----------------------------------------------------
    # Rate Limiting
    # ----------------------------------------------------
    def check_rate_limit(self, key: str = "default") -> RateLimitResult:
        """
        Verifies and records request quota under rate limiter.
        Raises RateLimitExceededError if limit is exceeded.
        """
        if self.rate_limiter is None:
            return RateLimitResult(
                allowed=True,
                limit=0,
                remaining=0,
                reset_after=0.0,
                retry_after=0,
                window_seconds=0.0,
            )
        result = self.rate_limiter.allow(key)
        if not result.allowed:
            raise RateLimitExceededError(
                f"Rate limit of {result.limit} requests per {int(result.window_seconds)}s exceeded. Please retry in {result.retry_after}s.",
                retry_after=result.retry_after,
            )
        return result

    # ----------------------------------------------------
    # Response Caching Helpers
    # ----------------------------------------------------
    def _lookup_cache(
        self,
        messages: List[Any],
        schema: Type[T],
        provider_name: str,
        model_name: str,
        temperature: float,
    ) -> Tuple[Optional[LLMResponse[T]], str]:
        """
        Computes deterministic cache key and checks response cache.
        Returns (cached_response, cache_key).
        Gracefully handles cache errors by returning (None, cache_key).
        """
        schema_name = getattr(schema, "__name__", str(schema))
        cache_key = generate_cache_key(
            messages=messages,
            provider=provider_name,
            model=model_name,
            schema_name=schema_name,
            temperature=temperature,
        )

        if self.cache is None:
            return None, cache_key

        try:
            cached = self.cache.get(cache_key)
            if cached is not None:
                parsed_val = cached.parsed
                if isinstance(parsed_val, dict) and hasattr(schema, "model_validate"):
                    try:
                        parsed_val = schema.model_validate(parsed_val)
                    except Exception:
                        pass
                return LLMResponse(
                    parsed=cast(Any, parsed_val),
                    raw=cached.raw,
                    raw_content=cached.raw,
                    execution_metadata=ExecutionMetadata(
                        provider=cached.provider,
                        model=cached.model,
                        attempts=0,
                        retries=0,
                        fallback_used=False,
                        cache_hit=True,
                        cache_key=cache_key,
                    ),
                ), cache_key
        except Exception as exc:
            logger.warning("Cache lookup error for key=%s: %s", cache_key[:16], exc)

        return None, cache_key

    def _write_cache(
        self,
        cache_key: str,
        resp: LLMResponse[T],
        provider_name: str,
        model_name: str,
    ) -> None:
        """
        Safely writes successful application response to cache.
        Gracefully catches any cache write exceptions so application is never broken.
        """
        if self.cache is None or resp.parsed is None:
            return
        try:
            raw_text = str(resp.raw or resp.raw_content or "")
            self.cache.set(
                cache_key,
                CachedResponse(
                    parsed=resp.parsed,
                    raw=raw_text,
                    provider=provider_name,
                    model=model_name,
                    created_at=time.time(),
                    expires_at=0.0,
                    cache_key=cache_key,
                ),
            )
        except Exception as exc:
            logger.warning("Cache write error for key=%s: %s", cache_key[:16], exc)

    # ----------------------------------------------------
    # Provider Routing & Properties
    # ----------------------------------------------------
    def route(
        self,
        provider_name: Optional[str] = None,
        model_name: Optional[str] = None,
        api_key: Optional[str] = None,
        temperature: Optional[float] = None,
    ) -> LLMProvider:
        """Executes routing decision and returns the instantiated primary provider."""
        if self._injected_provider is not None and provider_name is None:
            return self._injected_provider

        decision: RouteDecision = self.router.resolve_route(
            provider_override=provider_name,
            model_override=model_name or self._model_name,
        )

        resolved_temp = temperature if temperature is not None else self._temperature
        resolved_key = api_key or self._api_key

        return decision.provider_cls(
            model_name=decision.model_name,
            api_key=resolved_key,
            temperature=resolved_temp,
        )

    def route_fallback(
        self,
        primary_name: str,
        fallback_override: Optional[str] = None,
        model_override: Optional[str] = None,
        temperature: Optional[float] = None,
    ) -> Optional[LLMProvider]:
        """Executes fallback routing decision and returns the instantiated fallback provider if configured."""
        if self._injected_fallback is not None and fallback_override is None:
            return self._injected_fallback

        decision = self.router.resolve_fallback_route(
            primary_provider_name=primary_name,
            fallback_override=fallback_override,
            model_override=model_override,
        )
        if decision is None:
            return None

        resolved_temp = temperature if temperature is not None else self._temperature
        return decision.provider_cls(
            model_name=decision.model_name,
            api_key=None,
            temperature=resolved_temp,
        )

    def get_active_provider(self) -> LLMProvider:
        """Returns the cached active primary provider or routes a new one."""
        if self._active_provider is None:
            self._active_provider = self.route()
        return self._active_provider

    def get_active_fallback(self) -> Optional[LLMProvider]:
        """Returns the cached active fallback provider if configured."""
        if self._active_fallback is None:
            primary = self.get_active_provider()
            self._active_fallback = self.route_fallback(primary.provider_name)
        return self._active_fallback

    def get_provider(
        self,
        provider_name: Optional[str] = None,
        model_name: Optional[str] = None,
        api_key: Optional[str] = None,
        temperature: float = 0.0,
    ) -> LLMProvider:
        """Backward-compatible helper to route and return a provider."""
        return self.route(
            provider_name=provider_name,
            model_name=model_name,
            api_key=api_key,
            temperature=temperature,
        )

    @property
    def provider_name(self) -> str:
        """Returns the name of the routed primary provider."""
        return self.get_active_provider().provider_name

    @property
    def model_name(self) -> str:
        """Returns the model name of the routed primary provider."""
        return self.get_active_provider().model_name

    @property
    def api_key(self) -> Optional[str]:
        """Returns the API key of the routed primary provider."""
        return self.get_active_provider().api_key

    @property
    def llm(self) -> Any:
        """Returns the underlying chat model of the routed primary provider."""
        return self.get_active_provider().llm

    def get_structured_llm(self, schema: Type[T]) -> Any:
        """Returns a chat model bound to structured output schema for the routed primary provider."""
        return self.get_active_provider().get_structured_llm(schema)

    # ----------------------------------------------------
    # Resilient Structured Generation (Rate Limit -> Cache -> Retry -> Fallback)
    # ----------------------------------------------------
    def generate_structured(
        self,
        messages: List[Any],
        schema: Type[T],
        rate_limit_key: Optional[str] = None,
        rate_limit_acquired: bool = False,
    ) -> LLMResponse[T]:
        """
        Executes structured generation through the pipeline:
        1. Rate limiting check (if not pre-acquired)
        2. Cache lookup (returns cached response immediately on hit)
        3. Primary provider execution with bounded retries
        4. Fallback provider execution on primary retry exhaustion
        5. Cache storage of successful application responses
        """
        # Phase 0: Rate Limiting
        if not rate_limit_acquired and rate_limit_key is not None:
            self.check_rate_limit(rate_limit_key)

        primary = self.get_active_provider()

        # Phase 0.5: Response Cache Lookup (before provider invocation, retry, or fallback)
        cached_resp, cache_key = self._lookup_cache(
            messages=messages,
            schema=schema,
            provider_name=primary.provider_name,
            model_name=primary.model_name,
            temperature=self._temperature,
        )
        if cached_resp is not None:
            return cached_resp

        errors_encountered: List[str] = []
        total_attempts = 0
        total_retries = 0
        last_error: LLMGatewayError = RetryableProviderError("Execution failed without producing a response.")

        # Phase 1: Primary provider with bounded exponential backoff
        for attempt in range(self.retry_config.max_retries + 1):
            total_attempts += 1
            if attempt > 0:
                total_retries += 1

            try:
                resp = primary.generate_structured(messages, schema)
                resp.execution_metadata = ExecutionMetadata(
                    provider=primary.provider_name,
                    model=primary.model_name,
                    attempts=total_attempts,
                    retries=total_retries,
                    fallback_used=False,
                    errors_encountered=errors_encountered,
                    cache_hit=False,
                    cache_key=cache_key,
                )
                self._write_cache(cache_key, resp, primary.provider_name, primary.model_name)
                return resp
            except Exception as exc:
                classified = classify_error(exc)
                errors_encountered.append(f"{primary.provider_name}[attempt={attempt+1}]: {type(classified).__name__}")

                if isinstance(classified, PermanentProviderError):
                    raise classified from exc

                if attempt < self.retry_config.max_retries:
                    retry_after = extract_retry_after(exc)
                    delay = calculate_backoff(attempt, self.retry_config, retry_after)
                    self.retry_config.sleep_fn(delay)
                    continue

                last_error = classified

        # Phase 2: Secondary fallback provider (only for exhausted retryable transient errors)
        fallback = self.get_active_fallback()
        if fallback is not None and isinstance(last_error, RetryableProviderError):
            fb_retries = 0
            for fb_attempt in range(self.retry_config.max_retries + 1):
                total_attempts += 1
                if fb_attempt > 0:
                    fb_retries += 1

                try:
                    resp = fallback.generate_structured(messages, schema)
                    resp.execution_metadata = ExecutionMetadata(
                        provider=fallback.provider_name,
                        model=fallback.model_name,
                        attempts=total_attempts,
                        retries=total_retries + fb_retries,
                        fallback_used=True,
                        fallback_provider=fallback.provider_name,
                        errors_encountered=errors_encountered,
                        cache_hit=False,
                        cache_key=cache_key,
                    )
                    # Successful fallback response can be cached
                    self._write_cache(cache_key, resp, fallback.provider_name, fallback.model_name)
                    return resp
                except Exception as fb_exc:
                    fb_classified = classify_error(fb_exc)
                    errors_encountered.append(f"{fallback.provider_name}[attempt={fb_attempt+1}]: {type(fb_classified).__name__}")

                    if isinstance(fb_classified, PermanentProviderError):
                        raise fb_classified from fb_exc

                    if fb_attempt < self.retry_config.max_retries:
                        retry_after = extract_retry_after(fb_exc)
                        delay = calculate_backoff(fb_attempt, self.retry_config, retry_after)
                        self.retry_config.sleep_fn(delay)
                        continue

                    raise fb_classified from fb_exc

        raise last_error

    async def agenerate_structured(
        self,
        messages: List[Any],
        schema: Type[T],
        rate_limit_key: Optional[str] = None,
        rate_limit_acquired: bool = False,
    ) -> LLMResponse[T]:
        """
        Asynchronously executes structured generation through the pipeline:
        Rate limit -> Cache lookup -> Primary provider (retries) -> Fallback -> Cache write.
        """
        # Phase 0: Rate Limiting
        if not rate_limit_acquired and rate_limit_key is not None:
            self.check_rate_limit(rate_limit_key)

        primary = self.get_active_provider()

        # Phase 0.5: Response Cache Lookup
        cached_resp, cache_key = self._lookup_cache(
            messages=messages,
            schema=schema,
            provider_name=primary.provider_name,
            model_name=primary.model_name,
            temperature=self._temperature,
        )
        if cached_resp is not None:
            return cached_resp

        errors_encountered: List[str] = []
        total_attempts = 0
        total_retries = 0
        last_error: LLMGatewayError = RetryableProviderError("Execution failed without producing a response.")

        # Phase 1: Primary provider
        for attempt in range(self.retry_config.max_retries + 1):
            total_attempts += 1
            if attempt > 0:
                total_retries += 1

            try:
                resp = await primary.agenerate_structured(messages, schema)
                resp.execution_metadata = ExecutionMetadata(
                    provider=primary.provider_name,
                    model=primary.model_name,
                    attempts=total_attempts,
                    retries=total_retries,
                    fallback_used=False,
                    errors_encountered=errors_encountered,
                    cache_hit=False,
                    cache_key=cache_key,
                )
                self._write_cache(cache_key, resp, primary.provider_name, primary.model_name)
                return resp
            except Exception as exc:
                classified = classify_error(exc)
                errors_encountered.append(f"{primary.provider_name}[attempt={attempt+1}]: {type(classified).__name__}")

                if isinstance(classified, PermanentProviderError):
                    raise classified from exc

                if attempt < self.retry_config.max_retries:
                    retry_after = extract_retry_after(exc)
                    delay = calculate_backoff(attempt, self.retry_config, retry_after)
                    await self.retry_config.async_sleep_fn(delay)
                    continue

                last_error = classified

        # Phase 2: Fallback provider
        fallback = self.get_active_fallback()
        if fallback is not None and isinstance(last_error, RetryableProviderError):
            fb_retries = 0
            for fb_attempt in range(self.retry_config.max_retries + 1):
                total_attempts += 1
                if fb_attempt > 0:
                    fb_retries += 1

                try:
                    resp = await fallback.agenerate_structured(messages, schema)
                    resp.execution_metadata = ExecutionMetadata(
                        provider=fallback.provider_name,
                        model=fallback.model_name,
                        attempts=total_attempts,
                        retries=total_retries + fb_retries,
                        fallback_used=True,
                        fallback_provider=fallback.provider_name,
                        errors_encountered=errors_encountered,
                        cache_hit=False,
                        cache_key=cache_key,
                    )
                    self._write_cache(cache_key, resp, fallback.provider_name, fallback.model_name)
                    return resp
                except Exception as fb_exc:
                    fb_classified = classify_error(fb_exc)
                    errors_encountered.append(f"{fallback.provider_name}[attempt={fb_attempt+1}]: {type(fb_classified).__name__}")

                    if isinstance(fb_classified, PermanentProviderError):
                        raise fb_classified from fb_exc

                    if fb_attempt < self.retry_config.max_retries:
                        retry_after = extract_retry_after(fb_exc)
                        delay = calculate_backoff(fb_attempt, self.retry_config, retry_after)
                        await self.retry_config.async_sleep_fn(delay)
                        continue

                    raise fb_classified from fb_exc

        raise last_error

    # ----------------------------------------------------
    # Resilient and Safe Streaming
    # ----------------------------------------------------
    def stream(
        self,
        messages: List[Any],
        rate_limit_key: Optional[str] = None,
        rate_limit_acquired: bool = False,
    ) -> Iterator[LLMStreamChunk]:
        """
        Streams response chunks with rate limit check, cache lookup, retry, and fallback safety:
        - Rate limiting is checked BEFORE stream creation.
        - If cache hit: yields cached answer chunk and returns without invoking provider.
        - If failure occurs BEFORE any chunks are yielded: safe to retry and fallback.
        - Once output has begun streaming (`emitted_any = True`): mid-stream errors will NOT
          switch providers or restart the stream.
        - Only complete successful streams are cached. Partial or failed streams are never cached.
        """
        if not rate_limit_acquired and rate_limit_key is not None:
            self.check_rate_limit(rate_limit_key)

        return self._stream_internal(messages)

    def _stream_internal(self, messages: List[Any]) -> Iterator[LLMStreamChunk]:
        primary = self.get_active_provider()
        cache_key = generate_cache_key(
            messages=messages,
            provider=primary.provider_name,
            model=primary.model_name,
            temperature=self._temperature,
        )

        # Check cache
        if self.cache is not None:
            try:
                cached = self.cache.get(cache_key)
                if cached is not None:
                    cached_text = cached.raw or (cached.parsed.answer if hasattr(cached.parsed, "answer") else str(cached.parsed))
                    yield LLMStreamChunk(text=cached_text)
                    return
            except Exception as exc:
                logger.warning("Cache lookup error during streaming: %s", exc)

        stream_iter = None

        # Attempt to initialize stream from primary with retries
        for attempt in range(self.retry_config.max_retries + 1):
            try:
                candidate_iter = primary.stream(messages)
                first_chunk = next(candidate_iter, None)
                stream_iter = (first_chunk, candidate_iter)
                break
            except Exception as exc:
                classified = classify_error(exc)
                if isinstance(classified, PermanentProviderError) or attempt >= self.retry_config.max_retries:
                    fallback = self.get_active_fallback()
                    if fallback is not None and isinstance(classified, RetryableProviderError):
                        try:
                            fb_iter = fallback.stream(messages)
                            first_chunk = next(fb_iter, None)
                            stream_iter = (first_chunk, fb_iter)
                            break
                        except Exception as fb_exc:
                            raise classify_error(fb_exc) from fb_exc

                    raise classified from exc

                delay = calculate_backoff(attempt, self.retry_config, extract_retry_after(exc))
                self.retry_config.sleep_fn(delay)

        if stream_iter is None:
            return

        first_chunk, remaining_iter = stream_iter
        emitted_any = False
        accumulated_chunks: List[str] = []

        if first_chunk is not None:
            emitted_any = True
            accumulated_chunks.append(first_chunk.text)
            yield first_chunk

        try:
            for chunk in remaining_iter:
                emitted_any = True
                accumulated_chunks.append(chunk.text)
                yield chunk
        except Exception as exc:
            # Mid-stream error: terminate cleanly. Do NOT cache partial stream!
            raise classify_error(exc) from exc

        # Stream completed successfully: store in cache
        if self.cache is not None and emitted_any:
            try:
                full_text = "".join(accumulated_chunks)
                self.cache.set(
                    cache_key,
                    CachedResponse(
                        parsed=full_text,
                        raw=full_text,
                        provider=primary.provider_name,
                        model=primary.model_name,
                        created_at=time.time(),
                        expires_at=0.0,
                        cache_key=cache_key,
                    ),
                )
            except Exception as exc:
                logger.warning("Cache write error after stream completion: %s", exc)

    async def astream(
        self,
        messages: List[Any],
        rate_limit_key: Optional[str] = None,
        rate_limit_acquired: bool = False,
    ) -> AsyncIterator[LLMStreamChunk]:
        """
        Asynchronously streams response chunks with pre-creation rate limiting,
        cache lookup, and mid-stream corruption prevention.
        """
        if not rate_limit_acquired and rate_limit_key is not None:
            self.check_rate_limit(rate_limit_key)

        return self._astream_internal(messages)

    async def _astream_internal(self, messages: List[Any]) -> AsyncIterator[LLMStreamChunk]:
        primary = self.get_active_provider()
        cache_key = generate_cache_key(
            messages=messages,
            provider=primary.provider_name,
            model=primary.model_name,
            temperature=self._temperature,
        )

        if self.cache is not None:
            try:
                cached = self.cache.get(cache_key)
                if cached is not None:
                    cached_text = cached.raw or (cached.parsed.answer if hasattr(cached.parsed, "answer") else str(cached.parsed))
                    yield LLMStreamChunk(text=cached_text)
                    return
            except Exception as exc:
                logger.warning("Cache lookup error during async streaming: %s", exc)

        stream_iter = None

        for attempt in range(self.retry_config.max_retries + 1):
            try:
                candidate_iter = primary.astream(messages)
                try:
                    first_chunk = await candidate_iter.__anext__()
                    stream_iter = (first_chunk, candidate_iter)
                except StopAsyncIteration:
                    stream_iter = (None, candidate_iter)
                break
            except Exception as exc:
                classified = classify_error(exc)
                if isinstance(classified, PermanentProviderError) or attempt >= self.retry_config.max_retries:
                    fallback = self.get_active_fallback()
                    if fallback is not None and isinstance(classified, RetryableProviderError):
                        try:
                            fb_iter = fallback.astream(messages)
                            try:
                                fb_first = await fb_iter.__anext__()
                                stream_iter = (fb_first, fb_iter)
                            except StopAsyncIteration:
                                stream_iter = (None, fb_iter)
                            break
                        except Exception as fb_exc:
                            raise classify_error(fb_exc) from fb_exc

                    raise classified from exc

                delay = calculate_backoff(attempt, self.retry_config, extract_retry_after(exc))
                await self.retry_config.async_sleep_fn(delay)

        if stream_iter is None:
            return

        first_chunk, remaining_iter = stream_iter
        emitted_any = False
        accumulated_chunks: List[str] = []

        if first_chunk is not None:
            emitted_any = True
            accumulated_chunks.append(first_chunk.text)
            yield first_chunk

        try:
            async for chunk in remaining_iter:
                emitted_any = True
                accumulated_chunks.append(chunk.text)
                yield chunk
        except Exception as exc:
            # Mid-stream error: terminate cleanly. Do NOT cache partial stream!
            raise classify_error(exc) from exc

        # Successful completion: write to cache
        if self.cache is not None and emitted_any:
            try:
                full_text = "".join(accumulated_chunks)
                self.cache.set(
                    cache_key,
                    CachedResponse(
                        parsed=full_text,
                        raw=full_text,
                        provider=primary.provider_name,
                        model=primary.model_name,
                        created_at=time.time(),
                        expires_at=0.0,
                        cache_key=cache_key,
                    ),
                )
            except Exception as exc:
                logger.warning("Cache write error after async stream completion: %s", exc)
