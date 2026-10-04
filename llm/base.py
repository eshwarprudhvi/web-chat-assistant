"""
llm/base.py
===========
Abstract base provider interface for LLM Gateway.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, AsyncIterator, Iterator, List, Optional, Type, TypeVar

from pydantic import BaseModel

from llm.types import LLMResponse, LLMStreamChunk

T = TypeVar("T", bound=BaseModel)


class LLMProvider(ABC):
    """
    Minimal provider interface for the LLM Gateway.
    Defines capabilities required by WorkFlowHub: structured generation, streaming, and async execution.
    """

    @abstractmethod
    def __init__(
        self,
        model_name: Optional[str] = None,
        api_key: Optional[str] = None,
        temperature: float = 0.0,
    ) -> None:
        """Initialize provider with optional model, API key, and temperature."""
        pass

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Name of the provider (e.g. 'gemini', 'groq')."""
        pass

    @property
    @abstractmethod
    def model_name(self) -> str:
        """Configured model identifier."""
        pass

    @property
    @abstractmethod
    def api_key(self) -> Optional[str]:
        """API key used by the provider."""
        pass

    @property
    @abstractmethod
    def llm(self) -> Any:
        """Underlying chat model instance (LangChain-compatible)."""
        pass

    @abstractmethod
    def get_structured_llm(self, schema: Type[T]) -> Any:
        """Returns a chat model bound to structured output schema with raw access."""
        pass

    @abstractmethod
    def generate_structured(
        self,
        messages: List[Any],
        schema: Type[T],
    ) -> LLMResponse[T]:
        """
        Synchronously executes structured generation against the supplied messages.
        Returns parsed schema instance, token usage, and raw response.
        """
        pass

    @abstractmethod
    async def agenerate_structured(
        self,
        messages: List[Any],
        schema: Type[T],
    ) -> LLMResponse[T]:
        """
        Asynchronously executes structured generation against the supplied messages.
        """
        pass

    @abstractmethod
    def stream(
        self,
        messages: List[Any],
    ) -> Iterator[LLMStreamChunk]:
        """
        Synchronously streams text tokens and token usage metadata.
        """
        pass

    @abstractmethod
    def astream(
        self,
        messages: List[Any],
    ) -> AsyncIterator[LLMStreamChunk]:
        """
        Asynchronously streams text tokens and token usage metadata.
        """
        pass
