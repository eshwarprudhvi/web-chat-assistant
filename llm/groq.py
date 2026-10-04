"""
llm/groq.py
===========
Groq provider implementation for WorkFlowHub LLM Gateway.
Provides fast inference via Groq models (e.g. llama-3.3-70b-versatile, llama-3.1-8b-instant).
"""

from __future__ import annotations

import os
from typing import Any, AsyncIterator, Iterator, List, Optional, Type, TypeVar

from langchain_groq import ChatGroq
from pydantic import BaseModel, SecretStr

from llm.base import LLMProvider
from llm.types import LLMResponse, LLMStreamChunk, extract_token_usage

T = TypeVar("T", bound=BaseModel)

DEFAULT_GROQ_MODEL = "llama-3.3-70b-versatile"
DEFAULT_TEMPERATURE = 0.0


class GroqProvider(LLMProvider):
    """
    Secondary Groq provider using langchain-groq and the official Groq SDK.
    """

    def __init__(
        self,
        model_name: Optional[str] = None,
        api_key: Optional[str] = None,
        temperature: float = DEFAULT_TEMPERATURE,
    ) -> None:
        self._model_name = (
            model_name
            or os.getenv("GROQ_MODEL")
            or DEFAULT_GROQ_MODEL
        )
        self._api_key = api_key or os.getenv("GROQ_API_KEY")
        self._temperature = temperature

        if not self._api_key:
            raise ValueError("GROQ_API_KEY environment variable is missing in .env")

        self._llm = ChatGroq(
            model=self._model_name,
            api_key=SecretStr(self._api_key),
            temperature=self._temperature,
        )

    @property
    def provider_name(self) -> str:
        return "groq"

    @property
    def model_name(self) -> str:
        return self._model_name

    @property
    def api_key(self) -> Optional[str]:
        return self._api_key

    @property
    def llm(self) -> ChatGroq:
        return self._llm

    def get_structured_llm(self, schema: Type[T]) -> Any:
        return self._llm.with_structured_output(schema, include_raw=True)

    def generate_structured(
        self,
        messages: List[Any],
        schema: Type[T],
    ) -> LLMResponse[T]:
        structured_llm = self.get_structured_llm(schema)
        raw_output = structured_llm.invoke(messages)

        parsed: Optional[T] = None
        raw_msg: Any = None
        raw_content: Optional[str] = None

        if isinstance(raw_output, dict) and "parsed" in raw_output:
            parsed = raw_output["parsed"]
            raw_msg = raw_output.get("raw")
        elif isinstance(raw_output, BaseModel):
            parsed = raw_output  # type: ignore[assignment]
        elif isinstance(raw_output, dict):
            parsed = schema.model_validate(raw_output)

        if raw_msg is not None:
            c = getattr(raw_msg, "content", None)
            if isinstance(c, str):
                raw_content = c
            elif isinstance(c, list):
                raw_content = "".join(
                    p.get("text", "") for p in c if isinstance(p, dict) and "text" in p
                )

        usage = extract_token_usage(raw_msg)
        return LLMResponse(
            parsed=parsed,
            raw_content=raw_content,
            usage=usage,
            raw=raw_msg or raw_output,
        )

    async def agenerate_structured(
        self,
        messages: List[Any],
        schema: Type[T],
    ) -> LLMResponse[T]:
        structured_llm = self.get_structured_llm(schema)
        raw_output = await structured_llm.ainvoke(messages)

        parsed: Optional[T] = None
        raw_msg: Any = None
        raw_content: Optional[str] = None

        if isinstance(raw_output, dict) and "parsed" in raw_output:
            parsed = raw_output["parsed"]
            raw_msg = raw_output.get("raw")
        elif isinstance(raw_output, BaseModel):
            parsed = raw_output  # type: ignore[assignment]
        elif isinstance(raw_output, dict):
            parsed = schema.model_validate(raw_output)

        if raw_msg is not None:
            c = getattr(raw_msg, "content", None)
            if isinstance(c, str):
                raw_content = c
            elif isinstance(c, list):
                raw_content = "".join(
                    p.get("text", "") for p in c if isinstance(p, dict) and "text" in p
                )

        usage = extract_token_usage(raw_msg)
        return LLMResponse(
            parsed=parsed,
            raw_content=raw_content,
            usage=usage,
            raw=raw_msg or raw_output,
        )

    def stream(
        self,
        messages: List[Any],
    ) -> Iterator[LLMStreamChunk]:
        for chunk in self._llm.stream(messages):
            raw_c = chunk.content
            if isinstance(raw_c, str):
                text = raw_c
            elif isinstance(raw_c, list) and len(raw_c) > 0 and isinstance(raw_c[0], dict):
                text = raw_c[0].get("text", "")
            else:
                text = ""

            usage = extract_token_usage(chunk)
            yield LLMStreamChunk(text=text, usage=usage)

    async def astream(
        self,
        messages: List[Any],
    ) -> AsyncIterator[LLMStreamChunk]:
        async for chunk in self._llm.astream(messages):
            raw_c = chunk.content
            if isinstance(raw_c, str):
                text = raw_c
            elif isinstance(raw_c, list) and len(raw_c) > 0 and isinstance(raw_c[0], dict):
                text = raw_c[0].get("text", "")
            else:
                text = ""

            usage = extract_token_usage(chunk)
            yield LLMStreamChunk(text=text, usage=usage)
