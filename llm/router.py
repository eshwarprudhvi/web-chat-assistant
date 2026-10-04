"""
llm/router.py
=============
Deterministic routing layer for the LLM Gateway.
Evaluates configuration to select the active provider and fallback provider.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Dict, Optional, Type

from llm.base import LLMProvider
from llm.exceptions import ConfigurationError
from llm.gemini import GeminiProvider, DEFAULT_GEMINI_MODEL
from llm.groq import GroqProvider, DEFAULT_GROQ_MODEL

DEFAULT_PROVIDER = "gemini"

SUPPORTED_PROVIDERS: Dict[str, Type[LLMProvider]] = {
    "gemini": GeminiProvider,
    "groq": GroqProvider,
}

DEFAULT_MODELS: Dict[str, str] = {
    "gemini": DEFAULT_GEMINI_MODEL,
    "groq": DEFAULT_GROQ_MODEL,
}


@dataclass(frozen=True)
class RouteDecision:
    """The outcome of a deterministic routing resolution."""
    provider_name: str
    model_name: str
    provider_cls: Type[LLMProvider]


class LLMRouter:
    """
    Deterministic configuration-based router.
    Resolves primary and fallback providers and models from environment or explicit overrides.
    Fails fast with clear errors for invalid configurations.
    """

    def __init__(
        self,
        configured_provider: Optional[str] = None,
        configured_fallback: Optional[str] = None,
    ) -> None:
        self._configured_provider = configured_provider
        self._configured_fallback = configured_fallback
        # Validate configuration immediately at startup
        primary = self.resolve_route()
        self.resolve_fallback_route(primary.provider_name)

    def resolve_route(
        self,
        provider_override: Optional[str] = None,
        model_override: Optional[str] = None,
    ) -> RouteDecision:
        """
        Determines the active primary provider and model.

        Routing Rules:
        1. Check explicit provider_override, then configured_provider, then LLM_PROVIDER env.
        2. If none configured (or empty), default to 'gemini' (backward compatible).
        3. If configured value is not in SUPPORTED_PROVIDERS, raise ConfigurationError / ValueError immediately.
        4. Resolve model: explicit model_override -> provider-specific env var -> default model.
        """
        raw_provider = provider_override or self._configured_provider
        if raw_provider is None:
            raw_provider = os.getenv("LLM_PROVIDER")

        # Distinguish "no provider configured" from "invalid provider configured"
        if raw_provider is None or not raw_provider.strip():
            selected_provider = DEFAULT_PROVIDER
        else:
            selected_provider = raw_provider.strip().lower()

        if selected_provider not in SUPPORTED_PROVIDERS:
            supported_list = sorted(list(SUPPORTED_PROVIDERS.keys()))
            raise ConfigurationError(
                f"Invalid LLM provider configured: '{raw_provider}'. "
                f"Supported providers are: {supported_list}"
            )

        provider_cls = SUPPORTED_PROVIDERS[selected_provider]

        # Resolve model name
        if model_override:
            selected_model = model_override
        elif selected_provider == "gemini":
            selected_model = os.getenv("GEMINI_MODEL") or DEFAULT_MODELS["gemini"]
        elif selected_provider == "groq":
            selected_model = os.getenv("GROQ_MODEL") or DEFAULT_MODELS["groq"]
        else:
            selected_model = DEFAULT_MODELS.get(selected_provider, "default")

        return RouteDecision(
            provider_name=selected_provider,
            model_name=selected_model,
            provider_cls=provider_cls,
        )

    def resolve_fallback_route(
        self,
        primary_provider_name: str,
        fallback_override: Optional[str] = None,
        model_override: Optional[str] = None,
    ) -> Optional[RouteDecision]:
        """
        Determines the configured fallback provider and model.

        Fallback Rules:
        1. Check explicit fallback_override, then configured_fallback, then LLM_FALLBACK_PROVIDER env.
        2. If none configured or empty, return None (no fallback configured).
        3. If configured value is not in SUPPORTED_PROVIDERS, raise ConfigurationError immediately.
        4. If fallback provider is identical to primary provider, return None (prevent infinite loops).
        5. Resolve model for fallback provider.
        """
        raw_fallback = fallback_override or self._configured_fallback
        if raw_fallback is None:
            raw_fallback = os.getenv("LLM_FALLBACK_PROVIDER")

        if raw_fallback is None or not raw_fallback.strip():
            return None

        selected_fb = raw_fallback.strip().lower()

        if selected_fb not in SUPPORTED_PROVIDERS:
            supported_list = sorted(list(SUPPORTED_PROVIDERS.keys()))
            raise ConfigurationError(
                f"Invalid fallback LLM provider configured: '{raw_fallback}'. "
                f"Supported providers are: {supported_list}"
            )

        # Avoid self-referential fallback loop
        if selected_fb == primary_provider_name.lower():
            return None

        provider_cls = SUPPORTED_PROVIDERS[selected_fb]

        # Resolve model name for fallback
        if model_override:
            selected_model = model_override
        elif selected_fb == "gemini":
            selected_model = os.getenv("GEMINI_MODEL") or DEFAULT_MODELS["gemini"]
        elif selected_fb == "groq":
            selected_model = os.getenv("GROQ_MODEL") or DEFAULT_MODELS["groq"]
        else:
            selected_model = DEFAULT_MODELS.get(selected_fb, "default")

        return RouteDecision(
            provider_name=selected_fb,
            model_name=selected_model,
            provider_cls=provider_cls,
        )
