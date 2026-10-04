"""
llm/test_gateway.py
===================
Comprehensive Unit Tests for LLM Gateway:
- Step 1: Provider Abstraction
- Step 2: Model Routing
- Step 3: Retries and Fallbacks (All 16 Scenarios)

All external LLM API calls are strictly mocked.
No real Gemini or Groq API calls are made.
Zero real sleep delays (instantaneous backoff mocks).
"""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path
from typing import Any, AsyncIterator, Iterator, List, Optional, Type, TypeVar
from unittest.mock import AsyncMock, MagicMock, patch

# Ensure UTF-8 output on Windows consoles
if sys.platform == "win32":
    if hasattr(sys.stdout, "reconfigure"):
        getattr(sys.stdout, "reconfigure")(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        getattr(sys.stderr, "reconfigure")(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from pydantic import BaseModel
from rag.models import BuiltContext, ContextSource, GeneratedResponse, NavigationTarget
from rag.generator import AnswerGenerator
from llm.base import LLMProvider
from llm.gemini import GeminiProvider, DEFAULT_GEMINI_MODEL
from llm.groq import GroqProvider, DEFAULT_GROQ_MODEL
from llm.router import LLMRouter, RouteDecision, DEFAULT_PROVIDER, SUPPORTED_PROVIDERS
from llm.gateway import LLMGateway
from llm.cache import (
    BaseLLMCache,
    CacheConfig,
    CachedResponse,
    InMemoryTTLCache,
    generate_cache_key,
)
from llm.exceptions import (
    ConfigurationError,
    LLMGatewayError,
    PermanentProviderError,
    RateLimitExceededError,
    RetryableProviderError,
    classify_error,
    sanitize_error_message,
)
from llm.rate_limiter import (
    BaseRateLimiter,
    InMemorySlidingWindowRateLimiter,
    RateLimiterConfig,
    RateLimitResult,
)
from llm.retry import RetryConfig, calculate_backoff, extract_retry_after
from llm.types import ExecutionMetadata, LLMResponse, LLMStreamChunk, TokenUsage, extract_token_usage

T = TypeVar("T", bound=BaseModel)


class SampleSchema(BaseModel):
    title: str
    count: int


def get_mock_retry_config(max_retries: int = 2) -> RetryConfig:
    """Returns a test RetryConfig with zero delay and mocked sleep functions."""
    return RetryConfig(
        max_retries=max_retries,
        base_delay=0.0,
        max_delay=0.0,
        sleep_fn=MagicMock(),
        async_sleep_fn=AsyncMock(),
    )


def create_mock_provider(name: str = "mock_provider", model: str = "mock-model") -> MagicMock:
    """Helper creating a mocked LLMProvider."""
    provider = MagicMock(spec=LLMProvider)
    provider.provider_name = name
    provider.model_name = model
    provider.api_key = "mock-key"
    provider.llm = MagicMock()
    return provider


# ====================================================
# STEP 1 & 2: Provider Abstraction & Routing Tests
# ====================================================

def test_provider_interface_contract() -> None:
    print("Testing Provider interface contract...")
    try:
        LLMProvider()  # type: ignore[abstract]
        assert False, "LLMProvider abstract class should not be instantiable directly"
    except TypeError:
        pass

    class DummyProvider(LLMProvider):
        def __init__(self, model_name: Optional[str] = None, api_key: Optional[str] = None, temperature: float = 0.0) -> None:
            self._model_name = model_name or "dummy-model"
            self._api_key = api_key or "dummy-key"
            self._temperature = temperature

        @property
        def provider_name(self) -> str:
            return "dummy"

        @property
        def model_name(self) -> str:
            return self._model_name

        @property
        def api_key(self) -> Optional[str]:
            return self._api_key

        @property
        def llm(self) -> Any:
            return None

        def get_structured_llm(self, schema: Type[T]) -> Any:
            return None

        def generate_structured(self, messages: List[Any], schema: Type[T]) -> LLMResponse[T]:
            return LLMResponse()

        async def agenerate_structured(self, messages: List[Any], schema: Type[T]) -> LLMResponse[T]:
            return LLMResponse()

        def stream(self, messages: List[Any]) -> Iterator[LLMStreamChunk]:
            yield LLMStreamChunk(text="test")

        async def astream(self, messages: List[Any]) -> AsyncIterator[LLMStreamChunk]:
            yield LLMStreamChunk(text="test")

    dummy = DummyProvider()
    assert dummy.provider_name == "dummy"
    assert dummy.model_name == "dummy-model"
    print("✓ Provider interface contract passed.")


@patch("llm.gemini.ChatGoogleGenerativeAI")
def test_gemini_provider(mock_chat_cls: MagicMock) -> None:
    print("Testing GeminiProvider (mocked)...")
    mock_llm_instance = MagicMock()
    mock_chat_cls.return_value = mock_llm_instance

    provider = GeminiProvider(model_name="gemini-3.1-flash-lite", api_key="mock-key")
    assert provider.provider_name == "gemini"
    assert provider.model_name == "gemini-3.1-flash-lite"

    mock_structured = MagicMock()
    mock_llm_instance.with_structured_output.return_value = mock_structured
    mock_raw_msg = MagicMock()
    mock_raw_msg.content = '{"title": "Test", "count": 5}'
    mock_raw_msg.usage_metadata = {"input_tokens": 15, "output_tokens": 25, "total_tokens": 40}

    mock_parsed_obj = SampleSchema(title="Test", count=5)
    mock_structured.invoke.return_value = {"parsed": mock_parsed_obj, "raw": mock_raw_msg}

    res = provider.generate_structured(["msg1"], SampleSchema)
    assert res.parsed == mock_parsed_obj
    assert res.usage.total_tokens == 40
    print("✓ GeminiProvider passed.")


@patch("llm.groq.ChatGroq")
def test_groq_provider(mock_chat_cls: MagicMock) -> None:
    print("Testing GroqProvider (mocked)...")
    mock_llm_instance = MagicMock()
    mock_chat_cls.return_value = mock_llm_instance

    provider = GroqProvider(model_name="llama-3.3-70b-versatile", api_key="mock-key")
    assert provider.provider_name == "groq"
    assert provider.model_name == "llama-3.3-70b-versatile"

    mock_structured = MagicMock()
    mock_llm_instance.with_structured_output.return_value = mock_structured
    mock_raw_msg = MagicMock()
    mock_raw_msg.content = '{"title": "Groq", "count": 10}'
    mock_raw_msg.usage_metadata = {"input_tokens": 20, "output_tokens": 30, "total_tokens": 50}

    mock_parsed_obj = SampleSchema(title="Groq", count=10)
    mock_structured.invoke.return_value = {"parsed": mock_parsed_obj, "raw": mock_raw_msg}

    res = provider.generate_structured(["msg1"], SampleSchema)
    assert res.parsed == mock_parsed_obj
    assert res.usage.total_tokens == 50
    print("✓ GroqProvider passed.")


# ====================================================
# STEP 3: Retries, Backoff & Fallback Unit Tests
# ====================================================

# ----------------------------------------------------
# 1. Successful first attempt -> no retry
# ----------------------------------------------------
def test_retry_success_first_attempt() -> None:
    print("Testing Scenario 1: Successful first attempt → no retry...")
    mock_provider = create_mock_provider("gemini")
    retry_cfg = get_mock_retry_config(max_retries=2)

    expected_resp = SampleSchema(title="Direct", count=1)
    mock_provider.generate_structured.return_value = LLMResponse(parsed=expected_resp)

    gateway = LLMGateway(provider=mock_provider, retry_config=retry_cfg)
    resp = gateway.generate_structured(["msg"], SampleSchema)

    assert resp.parsed == expected_resp
    assert mock_provider.generate_structured.call_count == 1
    assert retry_cfg.sleep_fn.call_count == 0
    assert resp.execution_metadata is not None
    assert resp.execution_metadata.attempts == 1
    assert resp.execution_metadata.retries == 0
    assert resp.execution_metadata.fallback_used is False
    print("✓ Scenario 1 passed: Successful on first attempt, 0 retries.")


# ----------------------------------------------------
# 2. Transient failure -> retry
# ----------------------------------------------------
def test_retry_transient_failure_retries() -> None:
    print("Testing Scenario 2: Transient failure triggers retry with backoff...")
    mock_provider = create_mock_provider("gemini")
    retry_cfg = get_mock_retry_config(max_retries=2)

    # Fail attempt 1 with 503, succeed attempt 2
    expected_resp = SampleSchema(title="RetrySuccess", count=2)
    mock_provider.generate_structured.side_effect = [
        ConnectionError("Connection reset by peer"),
        LLMResponse(parsed=expected_resp),
    ]

    gateway = LLMGateway(provider=mock_provider, retry_config=retry_cfg)
    resp = gateway.generate_structured(["msg"], SampleSchema)

    assert resp.parsed == expected_resp
    assert mock_provider.generate_structured.call_count == 2
    assert retry_cfg.sleep_fn.call_count == 1
    assert resp.execution_metadata is not None
    assert resp.execution_metadata.attempts == 2
    assert resp.execution_metadata.retries == 1
    print("✓ Scenario 2 passed: Transient failure retried and slept with backoff.")


# ----------------------------------------------------
# 3. Transient failure -> retry -> success
# ----------------------------------------------------
def test_retry_transient_multi_attempt_success() -> None:
    print("Testing Scenario 3: Transient failure → retry → retry → success...")
    mock_provider = create_mock_provider("gemini")
    retry_cfg = get_mock_retry_config(max_retries=2)

    expected_resp = SampleSchema(title="Recovered", count=3)
    mock_provider.generate_structured.side_effect = [
        TimeoutError("Request timed out"),
        RetryableProviderError("503 Service Unavailable"),
        LLMResponse(parsed=expected_resp),
    ]

    gateway = LLMGateway(provider=mock_provider, retry_config=retry_cfg)
    resp = gateway.generate_structured(["msg"], SampleSchema)

    assert resp.parsed == expected_resp
    assert mock_provider.generate_structured.call_count == 3
    assert retry_cfg.sleep_fn.call_count == 2
    assert resp.execution_metadata is not None
    assert resp.execution_metadata.attempts == 3
    assert resp.execution_metadata.retries == 2
    print("✓ Scenario 3 passed: Multi-attempt retry successfully recovered.")


# ----------------------------------------------------
# 4. Retry limit reached -> failure
# ----------------------------------------------------
def test_retry_limit_reached_fails() -> None:
    print("Testing Scenario 4: Retry limit reached → failure...")
    mock_provider = create_mock_provider("gemini")
    retry_cfg = get_mock_retry_config(max_retries=2)

    mock_provider.generate_structured.side_effect = TimeoutError("Deadline exceeded")

    # No fallback provider configured
    gateway = LLMGateway(provider=mock_provider, retry_config=retry_cfg)
    try:
        gateway.generate_structured(["msg"], SampleSchema)
        assert False, "Expected RetryableProviderError after retries exhausted"
    except RetryableProviderError as exc:
        assert "Deadline exceeded" in str(exc) or "timeout" in str(exc).lower()

    # Initial attempt + 2 retries = 3 total attempts
    assert mock_provider.generate_structured.call_count == 3
    assert retry_cfg.sleep_fn.call_count == 2
    print("✓ Scenario 4 passed: Bounded retries stopped at limit.")


# ----------------------------------------------------
# 5. Invalid API key -> no retry
# ----------------------------------------------------
def test_no_retry_on_invalid_api_key() -> None:
    print("Testing Scenario 5: Invalid API key → no retry...")
    mock_provider = create_mock_provider("gemini")
    retry_cfg = get_mock_retry_config(max_retries=2)

    mock_provider.generate_structured.side_effect = Exception("401 Unauthorized: Invalid API key provided")

    gateway = LLMGateway(provider=mock_provider, retry_config=retry_cfg)
    try:
        gateway.generate_structured(["msg"], SampleSchema)
        assert False, "Expected PermanentProviderError on invalid API key"
    except PermanentProviderError:
        pass

    assert mock_provider.generate_structured.call_count == 1
    assert retry_cfg.sleep_fn.call_count == 0
    print("✓ Scenario 5 passed: Auth failure failed immediately with 0 retries.")


# ----------------------------------------------------
# 6. Invalid request -> no retry
# ----------------------------------------------------
def test_no_retry_on_invalid_request() -> None:
    print("Testing Scenario 6: Invalid request → no retry...")
    mock_provider = create_mock_provider("gemini")
    retry_cfg = get_mock_retry_config(max_retries=2)

    mock_provider.generate_structured.side_effect = Exception("400 Bad Request: Invalid argument supplied in schema")

    gateway = LLMGateway(provider=mock_provider, retry_config=retry_cfg)
    try:
        gateway.generate_structured(["msg"], SampleSchema)
        assert False, "Expected PermanentProviderError on bad request"
    except PermanentProviderError:
        pass

    assert mock_provider.generate_structured.call_count == 1
    assert retry_cfg.sleep_fn.call_count == 0
    print("✓ Scenario 6 passed: Bad request failed immediately with 0 retries.")


# ----------------------------------------------------
# 7. Configuration error -> no retry
# ----------------------------------------------------
def test_no_retry_on_configuration_error() -> None:
    print("Testing Scenario 7: Configuration error → no retry...")
    with patch.dict(os.environ, {"LLM_PROVIDER": "unsupported_llm_vendor"}):
        try:
            LLMGateway.from_env()
            assert False, "Expected ConfigurationError on unknown provider"
        except ConfigurationError as exc:
            assert "Invalid LLM provider configured" in str(exc)
    print("✓ Scenario 7 passed: Configuration error failed fast without retries.")


# ----------------------------------------------------
# 8. Primary succeeds -> fallback not used
# ----------------------------------------------------
def test_fallback_not_used_when_primary_succeeds() -> None:
    print("Testing Scenario 8: Primary succeeds → fallback not used...")
    mock_primary = create_mock_provider("gemini")
    mock_fallback = create_mock_provider("groq")
    retry_cfg = get_mock_retry_config(max_retries=2)

    expected_resp = SampleSchema(title="PrimarySucceeds", count=8)
    mock_primary.generate_structured.return_value = LLMResponse(parsed=expected_resp)

    gateway = LLMGateway(
        provider=mock_primary,
        fallback_provider_instance=mock_fallback,
        retry_config=retry_cfg,
    )
    resp = gateway.generate_structured(["msg"], SampleSchema)

    assert resp.parsed == expected_resp
    assert mock_primary.generate_structured.call_count == 1
    assert mock_fallback.generate_structured.call_count == 0
    assert resp.execution_metadata is not None
    assert resp.execution_metadata.fallback_used is False
    print("✓ Scenario 8 passed: Fallback untouched when primary succeeds.")


# ----------------------------------------------------
# 9. Primary transiently fails -> retries -> fallback provider succeeds
# ----------------------------------------------------
def test_fallback_succeeds_after_primary_exhausted() -> None:
    print("Testing Scenario 9: Primary transiently fails → retries → fallback provider succeeds...")
    mock_primary = create_mock_provider("gemini")
    mock_fallback = create_mock_provider("groq")
    retry_cfg = get_mock_retry_config(max_retries=2)

    mock_primary.generate_structured.side_effect = TimeoutError("Gemini timed out repeatedly")

    expected_resp = SampleSchema(title="FallbackSaved", count=9)
    mock_fallback.generate_structured.return_value = LLMResponse(parsed=expected_resp)

    gateway = LLMGateway(
        provider=mock_primary,
        fallback_provider_instance=mock_fallback,
        retry_config=retry_cfg,
    )
    resp = gateway.generate_structured(["msg"], SampleSchema)

    assert resp.parsed == expected_resp
    # Primary attempted 1 + 2 retries = 3
    assert mock_primary.generate_structured.call_count == 3
    # Fallback succeeded on attempt 1
    assert mock_fallback.generate_structured.call_count == 1
    assert resp.execution_metadata is not None
    assert resp.execution_metadata.fallback_used is True
    assert resp.execution_metadata.fallback_provider == "groq"
    print("✓ Scenario 9 passed: Fallback provider stepped in after primary retries exhausted.")


# ----------------------------------------------------
# 10. Primary fails permanently -> fallback not used
# ----------------------------------------------------
def test_fallback_not_used_on_permanent_failure() -> None:
    print("Testing Scenario 10: Primary fails permanently → fallback not used...")
    mock_primary = create_mock_provider("gemini")
    mock_fallback = create_mock_provider("groq")
    retry_cfg = get_mock_retry_config(max_retries=2)

    mock_primary.generate_structured.side_effect = Exception("401 Unauthorized: Invalid API key")

    gateway = LLMGateway(
        provider=mock_primary,
        fallback_provider_instance=mock_fallback,
        retry_config=retry_cfg,
    )
    try:
        gateway.generate_structured(["msg"], SampleSchema)
        assert False, "Expected PermanentProviderError"
    except PermanentProviderError:
        pass

    assert mock_primary.generate_structured.call_count == 1
    assert mock_fallback.generate_structured.call_count == 0
    print("✓ Scenario 10 passed: Permanent errors do not hide behind fallback.")


# ----------------------------------------------------
# 11. Fallback also fails -> safe final error
# ----------------------------------------------------
def test_fallback_also_fails_returns_safe_error() -> None:
    print("Testing Scenario 11: Fallback also fails → safe final error...")
    mock_primary = create_mock_provider("gemini")
    mock_fallback = create_mock_provider("groq")
    retry_cfg = get_mock_retry_config(max_retries=1)

    mock_primary.generate_structured.side_effect = TimeoutError("Primary timeout")
    mock_fallback.generate_structured.side_effect = ConnectionError("Fallback connection refused with secret key AIzaSyD987654321012345678901234567890")

    gateway = LLMGateway(
        provider=mock_primary,
        fallback_provider_instance=mock_fallback,
        retry_config=retry_cfg,
    )
    try:
        gateway.generate_structured(["msg"], SampleSchema)
        assert False, "Expected RetryableProviderError when fallback also fails"
    except RetryableProviderError as exc:
        # Verify secret was sanitized
        msg = str(exc)
        assert "AIzaSyD" not in msg
        assert "[REDACTED]" in msg or "Connection error" in msg

    print("✓ Scenario 11 passed: Fallback failure raised cleanly with secrets redacted.")


# ----------------------------------------------------
# 12. Primary == fallback -> no infinite loop
# ----------------------------------------------------
def test_primary_equals_fallback_no_infinite_loop() -> None:
    print("Testing Scenario 12: Primary == fallback → no infinite loop...")
    with patch.dict(os.environ, {"LLM_PROVIDER": "gemini", "LLM_FALLBACK_PROVIDER": "gemini", "GEMINI_API_KEY": "test-key"}):
        router = LLMRouter()
        fb_decision = router.resolve_fallback_route("gemini")
        assert fb_decision is None, "Fallback identical to primary must resolve to None"

        gateway = LLMGateway.from_env()
        assert gateway.get_active_fallback() is None
    print("✓ Scenario 12 passed: Infinite fallback loop prevented when primary == fallback.")


# ----------------------------------------------------
# 13. No fallback configured -> primary failure returned safely
# ----------------------------------------------------
def test_no_fallback_configured_returns_primary_error() -> None:
    print("Testing Scenario 13: No fallback configured → primary failure returned safely...")
    mock_primary = create_mock_provider("gemini")
    retry_cfg = get_mock_retry_config(max_retries=1)

    mock_primary.generate_structured.side_effect = TimeoutError("Primary timeout only")

    gateway = LLMGateway(
        provider=mock_primary,
        fallback_provider_instance=None,
        retry_config=retry_cfg,
    )
    try:
        gateway.generate_structured(["msg"], SampleSchema)
        assert False, "Expected error from primary"
    except RetryableProviderError as exc:
        assert "Primary timeout only" in str(exc) or "timeout" in str(exc).lower()

    assert mock_primary.generate_structured.call_count == 2
    print("✓ Scenario 13 passed: Original primary failure returned safely when no fallback configured.")


# ----------------------------------------------------
# 14. Successful stream remains unchanged
# ----------------------------------------------------
def test_streaming_success_unchanged() -> None:
    print("Testing Scenario 14: Successful stream remains unchanged...")
    mock_primary = create_mock_provider("gemini")
    retry_cfg = get_mock_retry_config(max_retries=2)

    chunks = [
        LLMStreamChunk(text="Hello ", usage=None),
        LLMStreamChunk(text="streaming ", usage=None),
        LLMStreamChunk(text="world!", usage=TokenUsage(input_tokens=10, output_tokens=3, total_tokens=13)),
    ]
    mock_primary.stream.return_value = iter(chunks)

    gateway = LLMGateway(provider=mock_primary, retry_config=retry_cfg)
    emitted = list(gateway.stream(["msg"]))

    assert len(emitted) == 3
    assert "".join(c.text for c in emitted) == "Hello streaming world!"
    assert emitted[-1].usage is not None
    assert emitted[-1].usage.total_tokens == 13
    print("✓ Scenario 14 passed: Normal streaming behavior fully preserved.")


# ----------------------------------------------------
# 15. Failure before output is emitted is handled safely (retries & fallback)
# ----------------------------------------------------
def test_streaming_failure_before_output_retries_and_falls_back() -> None:
    print("Testing Scenario 15: Failure before output is emitted is handled safely...")
    mock_primary = create_mock_provider("gemini")
    mock_fallback = create_mock_provider("groq")
    retry_cfg = get_mock_retry_config(max_retries=1)

    # Primary fails during initial stream connection
    def primary_fail_gen(msgs):
        raise ConnectionError("Primary connection failed before emitting chunks")

    mock_primary.stream.side_effect = primary_fail_gen

    # Fallback delivers the stream
    fb_chunks = [
        LLMStreamChunk(text="Fallback ", usage=None),
        LLMStreamChunk(text="stream", usage=None),
    ]
    mock_fallback.stream.return_value = iter(fb_chunks)

    gateway = LLMGateway(
        provider=mock_primary,
        fallback_provider_instance=mock_fallback,
        retry_config=retry_cfg,
    )
    emitted = list(gateway.stream(["msg"]))

    assert len(emitted) == 2
    assert "".join(c.text for c in emitted) == "Fallback stream"
    # Primary attempted twice (initial + 1 retry)
    assert mock_primary.stream.call_count == 2
    assert mock_fallback.stream.call_count == 1
    print("✓ Scenario 15 passed: Pre-emission streaming failure cleanly retried and switched to fallback.")


# ----------------------------------------------------
# 16. Failure after output begins does not produce duplicated/corrupted output
# ----------------------------------------------------
def test_streaming_mid_stream_failure_does_not_corrupt() -> None:
    print("Testing Scenario 16: Failure after output begins does not produce duplicate output...")
    mock_primary = create_mock_provider("gemini")
    mock_fallback = create_mock_provider("groq")
    retry_cfg = get_mock_retry_config(max_retries=2)

    # Primary emits 1 token, then crashes mid-stream
    def failing_stream(msgs):
        yield LLMStreamChunk(text="Partial token emitted...")
        raise ConnectionResetError("Socket broken mid-stream")

    mock_primary.stream.side_effect = failing_stream

    # Fallback should NEVER be called mid-stream
    mock_fallback.stream.return_value = iter([LLMStreamChunk(text="DUPLICATE FROM GROQ")])

    gateway = LLMGateway(
        provider=mock_primary,
        fallback_provider_instance=mock_fallback,
        retry_config=retry_cfg,
    )

    collected = []
    stream_gen = gateway.stream(["msg"])
    try:
        for chunk in stream_gen:
            collected.append(chunk.text)
    except Exception as exc:
        assert isinstance(exc, (RetryableProviderError, ConnectionResetError, LLMGatewayError))

    # Assert that only the partial chunk was received and Groq was NEVER invoked
    assert collected == ["Partial token emitted..."]
    assert mock_fallback.stream.call_count == 0
    print("✓ Scenario 16 passed: Mid-stream failure terminates cleanly without corrupting output or switching providers.")


# ----------------------------------------------------
# Backoff calculation and Retry-After verification
# ----------------------------------------------------
def test_backoff_calculation_and_retry_after() -> None:
    print("Testing backoff calculation and Retry-After parsing...")
    cfg = RetryConfig(max_retries=3, base_delay=1.0, max_delay=10.0)

    # Standard exponential backoff: 1.0, 2.0, 4.0, 8.0, capped at 10.0
    assert calculate_backoff(0, cfg) == 1.0
    assert calculate_backoff(1, cfg) == 2.0
    assert calculate_backoff(2, cfg) == 4.0
    assert calculate_backoff(3, cfg) == 8.0
    assert calculate_backoff(4, cfg) == 10.0  # capped at max_delay

    # Retry-After header overrides backoff
    assert calculate_backoff(0, cfg, retry_after=5.5) == 5.5
    assert calculate_backoff(0, cfg, retry_after=15.0) == 10.0  # capped at max_delay

    # Extract retry after from mock exception
    class MockRateLimit(Exception):
        headers = {"retry-after": "7.5"}

    assert extract_retry_after(MockRateLimit()) == 7.5

    class MockRegexMsg(Exception):
        pass

    assert extract_retry_after(MockRegexMsg("Rate limit reached. Please retry-after: 3.2 seconds")) == 3.2

    print("✓ Backoff calculation and Retry-After logic verified.")


# ----------------------------------------------------
# Generator Integration with Gateway Retries
# ----------------------------------------------------
def test_generator_with_gateway_retries() -> None:
    print("Testing Generator integration with Gateway retries...")
    mock_provider = create_mock_provider("gemini")
    retry_cfg = get_mock_retry_config(max_retries=2)

    expected_resp = GeneratedResponse(
        answer="Projects can be created at /app/projects.",
        navigation=NavigationTarget(route="/app/projects", url="http://localhost:3000/app/projects"),
        grounded=True,
        source_chunk_ids=["chunk_1"],
    )

    mock_msg = MagicMock()
    mock_msg.content = expected_resp.model_dump_json()
    mock_msg.usage_metadata = {"input_tokens": 100, "output_tokens": 50, "total_tokens": 150}

    # First attempt fails with transient timeout, second attempt succeeds
    mock_provider.generate_structured.side_effect = [
        TimeoutError("Gateway temporary timeout"),
        LLMResponse(parsed=expected_resp, raw=mock_msg),
    ]

    gateway = LLMGateway(provider=mock_provider, retry_config=retry_cfg)
    generator = AnswerGenerator(gateway=gateway)

    mock_src = ContextSource(
        chunk_id="chunk_1",
        route="/app/projects",
        url="http://localhost:3000/app/projects",
        page_title="Projects",
        section_title="Projects",
        content="Create projects under /app/projects.",
        selectors=["#create"],
        links=[],
        retrieval_rank=1,
    )
    context = BuiltContext(
        query="How do I create a project?",
        num_sources=1,
        sources=[mock_src],
        context_text="--- SOURCE 1 ---\nchunk_id: chunk_1\nroute: /app/projects\nurl: http://localhost:3000/app/projects\ncontent: Create projects under /app/projects.",
    )

    resp = generator.generate("How do I create a project?", context)
    assert resp.grounded is True
    assert resp.answer == expected_resp.answer
    assert mock_provider.generate_structured.call_count == 2
    assert retry_cfg.sleep_fn.call_count == 1
    print("✓ Generator integration with Gateway retries passed.")


# ====================================================
# STEP 4: RATE LIMITING UNIT TESTS (Deterministic)
# ====================================================

class MockClock:
    """Deterministic mock clock for testing sliding windows and TTL without sleeps."""
    def __init__(self, start_time: float = 1000.0) -> None:
        self.current_time = start_time

    def time(self) -> float:
        return self.current_time

    def advance(self, seconds: float) -> None:
        self.current_time += seconds


def test_rate_limit_below_and_at_limit() -> None:
    """1 & 2. Requests below and exactly at limit are allowed."""
    print("Testing Rate Limiter below and at limit...")
    clock = MockClock(1000.0)
    cfg = RateLimiterConfig(requests_limit=3, window_seconds=60.0, enabled=True)
    limiter = InMemorySlidingWindowRateLimiter(config=cfg, time_fn=clock.time)

    # 1st request
    r1 = limiter.allow("client_1")
    assert r1.allowed is True
    assert r1.remaining == 2
    assert r1.retry_after == 0

    # 2nd request
    r2 = limiter.allow("client_1")
    assert r2.allowed is True
    assert r2.remaining == 1

    # 3rd request (exactly at limit)
    r3 = limiter.allow("client_1")
    assert r3.allowed is True
    assert r3.remaining == 0
    print("✓ Requests below and at limit allowed correctly.")


def test_rate_limit_exceeding_and_window_expiration() -> None:
    """3 & 4. Exceeding limit is rejected; window expiration allows requests again."""
    print("Testing Rate Limiter exceeding limit and window expiration...")
    clock = MockClock(1000.0)
    cfg = RateLimiterConfig(requests_limit=2, window_seconds=60.0, enabled=True)
    limiter = InMemorySlidingWindowRateLimiter(config=cfg, time_fn=clock.time)

    # 2 allowed requests
    assert limiter.allow("client_1").allowed is True
    assert limiter.allow("client_1").allowed is True

    # 3rd request (exceeds limit)
    r3 = limiter.allow("client_1")
    assert r3.allowed is False
    assert r3.remaining == 0
    assert r3.retry_after > 0

    # Advance time past window (60.1s)
    clock.advance(60.1)

    # Should be allowed again
    r4 = limiter.allow("client_1")
    assert r4.allowed is True
    assert r4.remaining == 1
    print("✓ Rate limit rejection and window expiration passed.")


def test_rate_limit_key_isolation() -> None:
    """5. Separate limiter keys are isolated."""
    print("Testing Rate Limiter key isolation...")
    clock = MockClock(1000.0)
    cfg = RateLimiterConfig(requests_limit=1, window_seconds=60.0, enabled=True)
    limiter = InMemorySlidingWindowRateLimiter(config=cfg, time_fn=clock.time)

    assert limiter.allow("client_A").allowed is True
    assert limiter.allow("client_A").allowed is False

    # client_B should still have their quota
    assert limiter.allow("client_B").allowed is True
    print("✓ Separate limiter keys are isolated.")


def test_rate_limit_does_not_invoke_provider_retry_or_fallback() -> None:
    """6, 7, 8. Rate-limited request does NOT invoke provider, retries, or fallback."""
    print("Testing Rate Limiter rejects before provider, retries, or fallback...")
    clock = MockClock(1000.0)
    cfg = RateLimiterConfig(requests_limit=1, window_seconds=60.0, enabled=True)
    limiter = InMemorySlidingWindowRateLimiter(config=cfg, time_fn=clock.time)

    primary = create_mock_provider("gemini", "gemini-2.5-flash")
    fallback = create_mock_provider("groq", "llama-3.3-70b-versatile")
    retry_cfg = get_mock_retry_config()

    primary.generate_structured.return_value = LLMResponse(parsed=SampleSchema(title="T", count=1))

    gateway = LLMGateway(
        provider=primary,
        fallback_provider_instance=fallback,
        retry_config=retry_cfg,
        rate_limiter=limiter,
    )

    messages = [{"role": "user", "content": "hi"}]

    # Request 1: allowed
    resp1 = gateway.generate_structured(messages, SampleSchema, rate_limit_key="user_1")
    assert resp1.parsed is not None
    assert primary.generate_structured.call_count == 1

    # Request 2: rate limit exceeded
    try:
        gateway.generate_structured(messages, SampleSchema, rate_limit_key="user_1")
        assert False, "Should have raised RateLimitExceededError"
    except RateLimitExceededError as err:
        assert err.retry_after > 0

    # Ensure provider, retries, and fallback were NOT invoked for request 2
    assert primary.generate_structured.call_count == 1
    assert fallback.generate_structured.call_count == 0
    assert retry_cfg.sleep_fn.call_count == 0
    print("✓ Rate-limited request did not invoke provider, retries, or fallback.")


def test_rate_limit_streaming_before_stream_creation() -> None:
    """9. Streaming request is rate-limited before stream creation."""
    print("Testing Streaming request rate-limited before stream creation...")
    clock = MockClock(1000.0)
    cfg = RateLimiterConfig(requests_limit=1, window_seconds=60.0, enabled=True)
    limiter = InMemorySlidingWindowRateLimiter(config=cfg, time_fn=clock.time)

    primary = create_mock_provider("gemini", "gemini-2.5-flash")
    gateway = LLMGateway(provider=primary, rate_limiter=limiter)

    messages = [{"role": "user", "content": "stream"}]

    # 1st request allowed
    assert limiter.allow("user_stream").allowed is True

    # 2nd request rate-limited: calling stream() raises immediately before stream creation
    try:
        gateway.stream(messages, rate_limit_key="user_stream")
        assert False, "Calling stream() should have raised RateLimitExceededError immediately"
    except RateLimitExceededError as err:
        assert err.retry_after > 0

    assert primary.stream.call_count == 0
    print("✓ Streaming rate-limited before stream creation passed.")


def test_rate_limit_disabled_behavior() -> None:
    """11. Disabled rate limiting allows unlimited requests."""
    print("Testing disabled rate limiting...")
    clock = MockClock(1000.0)
    cfg = RateLimiterConfig(requests_limit=1, window_seconds=60.0, enabled=False)
    limiter = InMemorySlidingWindowRateLimiter(config=cfg, time_fn=clock.time)

    for _ in range(10):
        res = limiter.allow("client_unlimited")
        assert res.allowed is True
    print("✓ Disabled rate limiting allowed all requests.")


def test_rate_limit_config_from_env() -> None:
    """12. Configuration values are respected from environment."""
    print("Testing RateLimiterConfig.from_env()...")
    with patch.dict(os.environ, {
        "LLM_RATE_LIMIT_REQUESTS": "42",
        "LLM_RATE_LIMIT_WINDOW_SECONDS": "120",
        "LLM_RATE_LIMIT_ENABLED": "false",
    }):
        cfg = RateLimiterConfig.from_env()
        assert cfg.requests_limit == 42
        assert cfg.window_seconds == 120.0
        assert cfg.enabled is False
    print("✓ RateLimiterConfig.from_env() passed.")


# ====================================================
# STEP 5: RESPONSE CACHING UNIT TESTS (Deterministic)
# ====================================================

def test_cache_miss_calls_provider_and_stores() -> None:
    """13. First request -> cache miss -> provider called and stored in cache."""
    print("Testing Cache Miss calls provider and stores response...")
    clock = MockClock(2000.0)
    cache_cfg = CacheConfig(enabled=True, ttl_seconds=300.0)
    cache = InMemoryTTLCache(config=cache_cfg, time_fn=clock.time)

    primary = create_mock_provider("gemini", "gemini-2.5-flash")
    expected_resp = SampleSchema(title="Workflow Project", count=42)
    primary.generate_structured.return_value = LLMResponse(parsed=expected_resp, raw="raw-data")

    gateway = LLMGateway(provider=primary, cache=cache)
    messages = [{"role": "user", "content": "How do I create a workflow?"}]

    resp = gateway.generate_structured(messages, SampleSchema)
    assert resp.parsed == expected_resp
    assert primary.generate_structured.call_count == 1
    assert resp.execution_metadata is not None
    assert resp.execution_metadata.cache_hit is False
    assert resp.execution_metadata.attempts == 1
    print("✓ Cache miss called provider and stored response.")


def test_cache_hit_returns_cached_without_calling_provider() -> None:
    """14 & 15. Second identical request -> cache hit -> provider NOT called, correct application response returned."""
    print("Testing Cache Hit returns cached response without calling provider...")
    clock = MockClock(2000.0)
    cache_cfg = CacheConfig(enabled=True, ttl_seconds=300.0)
    cache = InMemoryTTLCache(config=cache_cfg, time_fn=clock.time)

    primary = create_mock_provider("gemini", "gemini-2.5-flash")
    expected_resp = SampleSchema(title="Workflow Project", count=42)
    primary.generate_structured.return_value = LLMResponse(parsed=expected_resp, raw="raw-data")

    gateway = LLMGateway(provider=primary, cache=cache)
    messages = [{"role": "user", "content": "How do I create a workflow?"}]

    # 1st call: Miss
    r1 = gateway.generate_structured(messages, SampleSchema)
    assert r1.parsed == expected_resp
    assert primary.generate_structured.call_count == 1

    # 2nd call: HIT!
    r2 = gateway.generate_structured(messages, SampleSchema)
    assert r2.parsed == expected_resp
    assert primary.generate_structured.call_count == 1  # Provider NOT called again!
    assert r2.execution_metadata is not None
    assert r2.execution_metadata.cache_hit is True
    assert r2.execution_metadata.attempts == 0  # 0 provider attempts on cache hit!
    print("✓ Cache hit returned cached response without provider invocation.")


def test_cache_isolation_query_provider_model_context() -> None:
    """16, 17, 18, 19. Different query, provider, model, or context produce cache misses."""
    print("Testing Cache isolation across query, provider, model, and context...")
    clock = MockClock(2000.0)
    cache = InMemoryTTLCache(config=CacheConfig(enabled=True, ttl_seconds=300.0), time_fn=clock.time)

    primary = create_mock_provider("gemini", "gemini-2.5-flash")
    primary.generate_structured.return_value = LLMResponse(parsed=SampleSchema(title="A", count=1))

    gateway = LLMGateway(provider=primary, cache=cache)

    msg_base = [{"role": "user", "content": "What is WorkflowHub?"}]
    msg_diff_query = [{"role": "user", "content": "What is a Sprint?"}]
    msg_diff_context = [
        {"role": "system", "content": "Context Version 2"},
        {"role": "user", "content": "What is WorkflowHub?"},
    ]

    # Call base
    gateway.generate_structured(msg_base, SampleSchema)
    assert primary.generate_structured.call_count == 1

    # Different query -> miss
    gateway.generate_structured(msg_diff_query, SampleSchema)
    assert primary.generate_structured.call_count == 2

    # Different context -> miss
    gateway.generate_structured(msg_diff_context, SampleSchema)
    assert primary.generate_structured.call_count == 3

    # Different provider (Gemini vs Groq) -> miss
    key_gemini = generate_cache_key(msg_base, provider="gemini", model="gemini-2.5-flash")
    key_groq = generate_cache_key(msg_base, provider="groq", model="gemini-2.5-flash")
    assert key_gemini != key_groq

    # Different model -> miss
    key_flash = generate_cache_key(msg_base, provider="gemini", model="gemini-2.5-flash")
    key_pro = generate_cache_key(msg_base, provider="gemini", model="gemini-1.5-pro")
    assert key_flash != key_pro
    print("✓ Cache isolation across query, provider, model, and context verified.")


def test_cache_ttl_expiration() -> None:
    """20. Expired entry behaves as a cache miss."""
    print("Testing Cache TTL expiration...")
    clock = MockClock(1000.0)
    cache = InMemoryTTLCache(config=CacheConfig(enabled=True, ttl_seconds=60.0), time_fn=clock.time)

    primary = create_mock_provider("gemini", "gemini-2.5-flash")
    primary.generate_structured.return_value = LLMResponse(parsed=SampleSchema(title="T", count=1))

    gateway = LLMGateway(provider=primary, cache=cache)
    messages = [{"role": "user", "content": "ttl check"}]

    # 1st call -> miss -> cached
    gateway.generate_structured(messages, SampleSchema)
    assert primary.generate_structured.call_count == 1

    # Advance 30 seconds -> within TTL -> HIT
    clock.advance(30.0)
    gateway.generate_structured(messages, SampleSchema)
    assert primary.generate_structured.call_count == 1

    # Advance another 35 seconds (total 65s > 60s TTL) -> EXPIRED -> MISS
    clock.advance(35.0)
    gateway.generate_structured(messages, SampleSchema)
    assert primary.generate_structured.call_count == 2
    print("✓ Cache TTL expiration correctly triggered cache miss.")


def test_cache_disabled_behavior() -> None:
    """21. Disabled cache always calls provider."""
    print("Testing disabled cache...")
    clock = MockClock(1000.0)
    cache = InMemoryTTLCache(config=CacheConfig(enabled=False), time_fn=clock.time)

    primary = create_mock_provider("gemini", "gemini-2.5-flash")
    primary.generate_structured.return_value = LLMResponse(parsed=SampleSchema(title="T", count=1))

    gateway = LLMGateway(provider=primary, cache=cache)
    messages = [{"role": "user", "content": "cache disabled"}]

    gateway.generate_structured(messages, SampleSchema)
    gateway.generate_structured(messages, SampleSchema)
    assert primary.generate_structured.call_count == 2
    print("✓ Disabled cache bypassed storage and retrieval.")


def test_cache_failures_not_cached() -> None:
    """22 & 23. Provider failures and fallback failures are never cached."""
    print("Testing Provider and fallback failures are NOT cached...")
    clock = MockClock(1000.0)
    cache = InMemoryTTLCache(config=CacheConfig(enabled=True), time_fn=clock.time)

    primary = create_mock_provider("gemini", "gemini-2.5-flash")
    primary.generate_structured.side_effect = TimeoutError("Provider timeout")

    gateway = LLMGateway(provider=primary, cache=cache, retry_config=get_mock_retry_config(max_retries=0))
    messages = [{"role": "user", "content": "fail test"}]

    try:
        gateway.generate_structured(messages, SampleSchema)
        assert False, "Should have failed"
    except Exception:
        pass

    # Verify nothing was added to cache
    assert len(cache._store) == 0
    print("✓ Failed requests were not cached.")


def test_cache_successful_fallback_cached() -> None:
    """24. Successful fallback response CAN be cached."""
    print("Testing successful fallback response is cached...")
    clock = MockClock(1000.0)
    cache = InMemoryTTLCache(config=CacheConfig(enabled=True), time_fn=clock.time)

    primary = create_mock_provider("gemini", "gemini-2.5-flash")
    primary.generate_structured.side_effect = TimeoutError("Primary dead")

    fallback = create_mock_provider("groq", "llama-3.3-70b-versatile")
    expected_resp = SampleSchema(title="From Groq Fallback", count=77)
    fallback.generate_structured.return_value = LLMResponse(parsed=expected_resp, raw="fb-raw")

    gateway = LLMGateway(
        provider=primary,
        fallback_provider_instance=fallback,
        cache=cache,
        retry_config=get_mock_retry_config(max_retries=0),
    )
    messages = [{"role": "user", "content": "fallback cache test"}]

    # 1st call: primary fails, fallback succeeds -> cached
    r1 = gateway.generate_structured(messages, SampleSchema)
    assert r1.parsed == expected_resp
    assert fallback.generate_structured.call_count == 1

    # 2nd call: Cache HIT! Primary and fallback are NOT called!
    r2 = gateway.generate_structured(messages, SampleSchema)
    assert r2.parsed == expected_resp
    assert primary.generate_structured.call_count == 1  # No additional calls
    assert fallback.generate_structured.call_count == 1  # No additional calls
    assert r2.execution_metadata is not None
    assert r2.execution_metadata.cache_hit is True
    print("✓ Successful fallback response cached and reused.")


def test_cache_backend_failures_graceful() -> None:
    """25 & 26. Cache backend get/set failures do not break the application."""
    print("Testing Cache backend get/set failures handle gracefully...")
    faulty_cache = MagicMock(spec=BaseLLMCache)
    faulty_cache.get.side_effect = RuntimeError("Redis connection lost")
    faulty_cache.set.side_effect = RuntimeError("Disk full")

    primary = create_mock_provider("gemini", "gemini-2.5-flash")
    expected_resp = SampleSchema(title="Resilient", count=1)
    primary.generate_structured.return_value = LLMResponse(parsed=expected_resp, raw="resilient-raw")

    gateway = LLMGateway(provider=primary, cache=faulty_cache)
    messages = [{"role": "user", "content": "resilience test"}]

    # Should not raise exception; should proceed to provider and succeed
    resp = gateway.generate_structured(messages, SampleSchema)
    assert resp.parsed == expected_resp
    assert primary.generate_structured.call_count == 1
    print("✓ Cache backend failures handled gracefully without breaking application.")


def test_rate_limit_applies_before_cache_lookup() -> None:
    """28. Rate limiting applies BEFORE cache lookup."""
    print("Testing Rate limiting applies before cache lookup...")
    clock = MockClock(1000.0)
    limiter = InMemorySlidingWindowRateLimiter(
        config=RateLimiterConfig(requests_limit=1, window_seconds=60.0),
        time_fn=clock.time,
    )
    cache = InMemoryTTLCache(config=CacheConfig(enabled=True), time_fn=clock.time)

    primary = create_mock_provider("gemini", "gemini-2.5-flash")
    primary.generate_structured.return_value = LLMResponse(parsed=SampleSchema(title="T", count=1))

    gateway = LLMGateway(provider=primary, rate_limiter=limiter, cache=cache)
    messages = [{"role": "user", "content": "rl before cache"}]

    # 1st request -> allowed -> cached
    gateway.generate_structured(messages, SampleSchema, rate_limit_key="client_x")

    # 2nd request -> identical query is in cache, BUT rate limit is exceeded!
    try:
        gateway.generate_structured(messages, SampleSchema, rate_limit_key="client_x")
        assert False, "Should have been rejected by rate limiter before cache hit"
    except RateLimitExceededError:
        pass
    print("✓ Rate limiting correctly applies before cache lookup.")


def main() -> None:
    print("==================================================")
    print("Running LLM Gateway Unit Tests (Steps 1, 2, 3, 4, 5)")
    print("==================================================")
    # Step 1 & 2 tests
    test_provider_interface_contract()
    test_gemini_provider()
    test_groq_provider()

    # Step 3 Retry tests
    test_retry_success_first_attempt()
    test_retry_transient_failure_retries()
    test_retry_transient_multi_attempt_success()
    test_retry_limit_reached_fails()

    # Step 3 Non-retryable tests
    test_no_retry_on_invalid_api_key()
    test_no_retry_on_invalid_request()
    test_no_retry_on_configuration_error()

    # Step 3 Fallback tests
    test_fallback_not_used_when_primary_succeeds()
    test_fallback_succeeds_after_primary_exhausted()
    test_fallback_not_used_on_permanent_failure()
    test_fallback_also_fails_returns_safe_error()
    test_primary_equals_fallback_no_infinite_loop()
    test_no_fallback_configured_returns_primary_error()

    # Step 3 Streaming tests
    test_streaming_success_unchanged()
    test_streaming_failure_before_output_retries_and_falls_back()
    test_streaming_mid_stream_failure_does_not_corrupt()

    # Backoff & Generator integration
    test_backoff_calculation_and_retry_after()
    test_generator_with_gateway_retries()

    # Step 4 Rate Limiting tests
    test_rate_limit_below_and_at_limit()
    test_rate_limit_exceeding_and_window_expiration()
    test_rate_limit_key_isolation()
    test_rate_limit_does_not_invoke_provider_retry_or_fallback()
    test_rate_limit_streaming_before_stream_creation()
    test_rate_limit_disabled_behavior()
    test_rate_limit_config_from_env()

    # Step 5 Response Caching tests
    test_cache_miss_calls_provider_and_stores()
    test_cache_hit_returns_cached_without_calling_provider()
    test_cache_isolation_query_provider_model_context()
    test_cache_ttl_expiration()
    test_cache_disabled_behavior()
    test_cache_failures_not_cached()
    test_cache_successful_fallback_cached()
    test_cache_backend_failures_graceful()
    test_rate_limit_applies_before_cache_lookup()

    print("==================================================")
    print("ALL 35 UNIT TESTS PASSED SUCCESSFULLY!")
    print("==================================================")


if __name__ == "__main__":
    main()

