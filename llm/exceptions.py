"""
llm/exceptions.py
=================
Error hierarchy and classification for the LLM Gateway.
Distinguishes retryable transient failures from permanent non-retryable failures.
Safely strips secrets from error messages.
"""

from __future__ import annotations

import re
from typing import Any, Optional

# Regex pattern for sanitizing API keys from error messages
SECRET_PATTERN = re.compile(
    r"(AIza[0-9A-Za-z-_]{20,}|gsk_[0-9A-Za-z]{20,}|sk-[0-9A-Za-z-_]{20,}|Bearer\s+[A-Za-z0-9\._\-]+)",
    re.IGNORECASE,
)


def sanitize_error_message(msg: str) -> str:
    """Replaces any potential API keys or tokens with [REDACTED]."""
    if not msg:
        return ""
    return SECRET_PATTERN.sub("[REDACTED]", str(msg))


class LLMGatewayError(Exception):
    """Base exception for all LLM Gateway errors."""

    def __init__(self, message: str, original_error: Optional[Exception] = None) -> None:
        self.raw_message = message
        self.sanitized_message = sanitize_error_message(message)
        self.original_error = original_error
        super().__init__(self.sanitized_message)


class RetryableProviderError(LLMGatewayError):
    """
    Transient failures eligible for retry and fallback.
    Includes timeouts, temporary connection drops, 5xx server errors, and rate limits.
    """
    pass


class PermanentProviderError(LLMGatewayError):
    """
    Non-retryable failures that must NOT trigger retries or fallbacks.
    Includes authentication errors, invalid API keys, bad requests, and client validation errors.
    """
    pass


class ConfigurationError(LLMGatewayError):
    """Raised when provider configuration or routing parameters are invalid."""
    pass


class UnsupportedCapabilityError(LLMGatewayError):
    """Raised when a provider is asked to perform an unsupported feature."""
    pass


class RateLimitExceededError(LLMGatewayError):
    """
    Raised when an application LLM request exceeds configured rate limits.
    Indicates that the request must be rejected without calling providers, retrying, or falling back.
    """

    def __init__(
        self,
        message: str = "Rate limit exceeded. Too many requests.",
        retry_after: int = 60,
        original_error: Optional[Exception] = None,
    ) -> None:
        super().__init__(message, original_error=original_error)
        self.retry_after = retry_after


def classify_error(exc: Exception) -> LLMGatewayError:
    """
    Classifies an arbitrary exception into a categorized LLMGatewayError.
    Distinguishes transient retryable errors from permanent non-retryable errors.
    """
    if isinstance(exc, LLMGatewayError):
        return exc

    # Check exception type name
    type_name = type(exc).__name__.lower()
    msg = str(exc).lower()

    # 1. Non-retryable: Authentication / Authorization / Bad Request
    if any(k in type_name for k in ["authentication", "permissiondenied", "badrequest", "notfound", "unprocessable"]):
        return PermanentProviderError(f"Permanent provider failure: {str(exc)}", original_error=exc)

    if any(k in msg for k in ["api key", "unauthorized", "forbidden", "permission denied", "invalid_api_key", "authentication"]):
        return PermanentProviderError(f"Authentication failure: {str(exc)}", original_error=exc)

    if any(k in msg for k in ["bad request", "invalid argument", "validation error", "malformed"]):
        return PermanentProviderError(f"Invalid request: {str(exc)}", original_error=exc)

    # Check HTTP status codes if exposed directly on exception
    status_code = getattr(exc, "status_code", None) or getattr(exc, "code", None) or getattr(exc, "http_status", None)
    if isinstance(status_code, int):
        if status_code in (401, 403):
            return PermanentProviderError(f"Authentication failure ({status_code}): {str(exc)}", original_error=exc)
        if status_code in (400, 404, 422):
            return PermanentProviderError(f"Invalid request ({status_code}): {str(exc)}", original_error=exc)
        if status_code == 429:
            return RetryableProviderError(f"Rate limit exceeded (429): {str(exc)}", original_error=exc)
        if status_code >= 500:
            return RetryableProviderError(f"Server error ({status_code}): {str(exc)}", original_error=exc)

    # 2. Retryable: Timeouts, Network Drops, Rate Limits, 5xx
    if any(k in type_name for k in ["timeout", "connection", "ratelimit", "internalserver", "serviceunavailable"]):
        return RetryableProviderError(f"Transient provider failure: {str(exc)}", original_error=exc)

    if isinstance(exc, (TimeoutError, ConnectionError, BrokenPipeError)):
        return RetryableProviderError(f"Network timeout/connection error: {str(exc)}", original_error=exc)

    if any(k in msg for k in [
        "timed out", "timeout", "connection reset", "connection refused",
        "rate limit", "too many requests", "resource exhausted", "429",
        "500", "502", "503", "504", "service unavailable", "bad gateway",
        "internal server error", "overloaded",
    ]):
        return RetryableProviderError(f"Transient provider failure: {str(exc)}", original_error=exc)

    # 3. Default to PermanentProviderError for unknown errors to avoid infinite retry loops on bugs
    return PermanentProviderError(f"Non-retryable error: {str(exc)}", original_error=exc)
