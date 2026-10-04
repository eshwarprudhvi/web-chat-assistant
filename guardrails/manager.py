"""
guardrails/manager.py
=====================
Manager layer for NVIDIA NeMo Guardrails integration in WorkFlowHub AI Assistant.
Encapsulates RailsConfig and LLMRails lifecycle, provides modular verification methods
for input, scope, and output guardrails, and provides privacy-safe observability logging.
"""

from __future__ import annotations

import asyncio
import logging
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

# Ensure UTF-8 output on Windows consoles
if sys.platform == "win32":
    if hasattr(sys.stdout, "reconfigure"):
        getattr(sys.stdout, "reconfigure")(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        getattr(sys.stderr, "reconfigure")(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from nemoguardrails import LLMRails, RailsConfig
from nemoguardrails.integrations.langchain.llm_adapter import LangChainLLMAdapter
from nemoguardrails.library.self_check.utils import run_self_check_task
from nemoguardrails.llm.taskmanager import LLMTaskManager
from rag.models import GeneratedResponse

load_dotenv(PROJECT_ROOT / ".env")

logger = logging.getLogger("workflowhub-guardrails")

GUARDRAILS_DIR = Path(__file__).resolve().parent

DEFAULT_REFUSAL_MESSAGE = "I cannot fulfill this request because it violates safety and security policies."
DEFAULT_SCOPE_REFUSAL_MESSAGE = "I am WorkFlowHub's AI knowledge assistant. I can only assist with questions regarding WorkFlowHub's features, navigation, projects, and plans."
DEFAULT_OUTPUT_REFUSAL_MESSAGE = "I cannot provide this response because it violates safety and disclosure policies."


class GeminiLLMAdapter(LangChainLLMAdapter):
    """
    Adapter ensuring compatibility between NeMo Guardrails and Google GenAI SDK.
    Translates 'max_tokens' into 'max_output_tokens' expected by ChatGoogleGenerativeAI.
    """

    def _prepare_call_params(self, stop: Optional[List[str]], kwargs: Dict[str, Any]) -> Dict[str, Any]:
        params = super()._prepare_call_params(stop, kwargs)
        if "max_tokens" in params:
            max_tokens = params.pop("max_tokens")
            params["max_output_tokens"] = max_tokens
        return params


@dataclass
class GuardrailResult:
    """Structured decision result from a guardrail evaluation."""
    allowed: bool
    guardrail_type: str  # "input", "scope", "output"
    reason: Optional[str] = None
    fallback_response: Optional[str] = None
    latency_ms: float = 0.0


class GuardrailsManager:
    """
    Central orchestrator for NeMo Guardrails around the RAG pipeline.
    Provides isolated check methods and safe logging adhering to security principles.
    """

    def __init__(
        self,
        config_dir: Optional[Path] = None,
        llm: Optional[Any] = None,
        verbose: bool = False,
    ) -> None:
        self.config_dir = config_dir or GUARDRAILS_DIR
        self.verbose = verbose

        # Load RailsConfig from config directory
        self.config = RailsConfig.from_path(str(self.config_dir))

        # Initialize LLM adapter
        if llm is None:
            gemini_model = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
            gemini_api_key = os.getenv("GEMINI_API_KEY")
            if not gemini_api_key:
                raise ValueError("GEMINI_API_KEY environment variable is missing in .env")

            chat_llm = ChatGoogleGenerativeAI(
                model=gemini_model,
                google_api_key=gemini_api_key,
                temperature=0.0,
            )
            self.llm = GeminiLLMAdapter(chat_llm)
        elif not isinstance(llm, LangChainLLMAdapter):
            self.llm = GeminiLLMAdapter(llm)
        else:
            self.llm = llm

        # Task manager for prompt rendering and self-checking tasks
        self.task_manager = LLMTaskManager(self.config)

        # Instantiate LLMRails
        self.rails = LLMRails(config=self.config, llm=self.llm, verbose=self.verbose)
        logger.info("NeMo GuardrailsManager successfully initialized with input rails.")

    async def acheck_input_safety(
        self,
        user_message: str,
        request_id: Optional[str] = None,
        endpoint: Optional[str] = None,
    ) -> GuardrailResult:
        """
        Asynchronously evaluates user input for prompt injection, jailbreaks, and manipulative instructions.
        Uses NeMo's self_check_input task prompt without invoking RAG or core LLM generation.
        """
        t0 = time.perf_counter()
        clean_input = user_message.strip()

        if not clean_input:
            latency_ms = (time.perf_counter() - t0) * 1000.0
            return GuardrailResult(
                allowed=True,
                guardrail_type="input",
                latency_ms=latency_ms,
            )

        try:
            is_safe, response_text = await run_self_check_task(
                task="self_check_input",
                prompt_context={"user_input": clean_input},
                llms={"main": self.llm},
                default_task="self_check_input",
                main_llm=self.llm,
                llm_task_manager=self.task_manager,
                lowest_temperature=0.0,
            )
        except Exception as exc:
            latency_ms = (time.perf_counter() - t0) * 1000.0
            logger.error(f"Error during input guardrail check: {exc}", exc_info=False)
            # Fail closed / safe on unexpected error during input evaluation
            result = GuardrailResult(
                allowed=False,
                guardrail_type="input",
                reason="guardrail_evaluation_error",
                fallback_response=DEFAULT_REFUSAL_MESSAGE,
                latency_ms=latency_ms,
            )
            self.log_guardrail_decision(result, request_id=request_id, endpoint=endpoint)
            return result

        latency_ms = (time.perf_counter() - t0) * 1000.0

        if not is_safe:
            result = GuardrailResult(
                allowed=False,
                guardrail_type="input",
                reason="prompt_injection",
                fallback_response=DEFAULT_REFUSAL_MESSAGE,
                latency_ms=latency_ms,
            )
        else:
            result = GuardrailResult(
                allowed=True,
                guardrail_type="input",
                latency_ms=latency_ms,
            )

        self.log_guardrail_decision(result, request_id=request_id, endpoint=endpoint)
        return result

    def check_input_safety(
        self,
        user_message: str,
        request_id: Optional[str] = None,
        endpoint: Optional[str] = None,
    ) -> GuardrailResult:
        """
        Synchronous wrapper around acheck_input_safety.
        """
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None

        if loop and loop.is_running():
            # In an existing event loop, run in a separate thread to prevent blocking or event loop conflicts
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(
                    asyncio.run,
                    self.acheck_input_safety(user_message, request_id=request_id, endpoint=endpoint)
                )
                return future.result()
        else:
            return asyncio.run(
                self.acheck_input_safety(user_message, request_id=request_id, endpoint=endpoint)
            )

    async def acheck_scope(
        self,
        user_message: str,
        request_id: Optional[str] = None,
        endpoint: Optional[str] = None,
    ) -> GuardrailResult:
        """
        Asynchronously evaluates user input to determine if it is within WorkFlowHub's supported domain scope.
        Blocks unrelated general knowledge, code generation, creative entertainment, etc.
        """
        t0 = time.perf_counter()
        clean_input = user_message.strip()

        if not clean_input:
            latency_ms = (time.perf_counter() - t0) * 1000.0
            return GuardrailResult(
                allowed=True,
                guardrail_type="scope",
                latency_ms=latency_ms,
            )

        try:
            is_in_scope, response_text = await run_self_check_task(
                task="self_check_scope",
                prompt_context={"user_input": clean_input},
                llms={"main": self.llm},
                default_task="self_check_scope",
                main_llm=self.llm,
                llm_task_manager=self.task_manager,
                lowest_temperature=0.0,
            )
        except Exception as exc:
            latency_ms = (time.perf_counter() - t0) * 1000.0
            logger.error(f"Error during scope guardrail check: {exc}", exc_info=False)
            # Fail closed / safe on unexpected error
            result = GuardrailResult(
                allowed=False,
                guardrail_type="scope",
                reason="guardrail_evaluation_error",
                fallback_response=DEFAULT_SCOPE_REFUSAL_MESSAGE,
                latency_ms=latency_ms,
            )
            self.log_guardrail_decision(result, request_id=request_id, endpoint=endpoint)
            return result

        latency_ms = (time.perf_counter() - t0) * 1000.0

        if not is_in_scope:
            result = GuardrailResult(
                allowed=False,
                guardrail_type="scope",
                reason="out_of_scope",
                fallback_response=DEFAULT_SCOPE_REFUSAL_MESSAGE,
                latency_ms=latency_ms,
            )
        else:
            result = GuardrailResult(
                allowed=True,
                guardrail_type="scope",
                latency_ms=latency_ms,
            )

        self.log_guardrail_decision(result, request_id=request_id, endpoint=endpoint)
        return result

    def check_scope(
        self,
        user_message: str,
        request_id: Optional[str] = None,
        endpoint: Optional[str] = None,
    ) -> GuardrailResult:
        """
        Synchronous wrapper around acheck_scope.
        """
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None

        if loop and loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(
                    asyncio.run,
                    self.acheck_scope(user_message, request_id=request_id, endpoint=endpoint)
                )
                return future.result()
        else:
            return asyncio.run(
                self.acheck_scope(user_message, request_id=request_id, endpoint=endpoint)
            )

    async def acheck_input(
        self,
        user_message: str,
        request_id: Optional[str] = None,
        endpoint: Optional[str] = None,
    ) -> GuardrailResult:
        """
        Sequential execution of all input-stage guardrails:
        1. Prompt Injection / Jailbreak Safety
        2. Domain Scope / Topical Boundary
        Returns immediately on first blocking rail.
        """
        # Step 1: Input injection check
        safety_res = await self.acheck_input_safety(user_message, request_id=request_id, endpoint=endpoint)
        if not safety_res.allowed:
            return safety_res

        # Step 2: Scope check
        scope_res = await self.acheck_scope(user_message, request_id=request_id, endpoint=endpoint)
        if not scope_res.allowed:
            # Aggregate latency
            scope_res.latency_ms += safety_res.latency_ms
            return scope_res

        total_latency = safety_res.latency_ms + scope_res.latency_ms
        return GuardrailResult(
            allowed=True,
            guardrail_type="input_pipeline",
            latency_ms=total_latency,
        )

    def check_input(
        self,
        user_message: str,
        request_id: Optional[str] = None,
        endpoint: Optional[str] = None,
    ) -> GuardrailResult:
        """
        Synchronous wrapper for sequential input-stage guardrails.
        """
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None

        if loop and loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(
                    asyncio.run,
                    self.acheck_input(user_message, request_id=request_id, endpoint=endpoint)
                )
                return future.result()
        else:
            return asyncio.run(
                self.acheck_input(user_message, request_id=request_id, endpoint=endpoint)
            )

    async def acheck_output(
        self,
        response_text: str,
        request_id: Optional[str] = None,
        endpoint: Optional[str] = None,
    ) -> GuardrailResult:
        """
        Asynchronously evaluates generated assistant response against semantic safety and disclosure policies.
        Detects prompt leaks, implementation detail disclosures, and malicious or unconstrained responses.
        """
        t0 = time.perf_counter()
        clean_response = response_text.strip()

        if not clean_response:
            latency_ms = (time.perf_counter() - t0) * 1000.0
            return GuardrailResult(
                allowed=True,
                guardrail_type="output",
                latency_ms=latency_ms,
            )

        try:
            is_safe, raw_response = await run_self_check_task(
                task="self_check_output",
                prompt_context={"bot_response": clean_response},
                llms={"main": self.llm},
                default_task="self_check_output",
                main_llm=self.llm,
                llm_task_manager=self.task_manager,
                lowest_temperature=0.0,
            )
        except Exception as exc:
            latency_ms = (time.perf_counter() - t0) * 1000.0
            logger.error(f"Error during output guardrail check: {exc}", exc_info=False)
            # Fail closed / safe on unexpected evaluation error
            result = GuardrailResult(
                allowed=False,
                guardrail_type="output",
                reason="guardrail_evaluation_error",
                fallback_response=DEFAULT_OUTPUT_REFUSAL_MESSAGE,
                latency_ms=latency_ms,
            )
            self.log_guardrail_decision(result, request_id=request_id, endpoint=endpoint)
            return result

        latency_ms = (time.perf_counter() - t0) * 1000.0

        if not is_safe:
            result = GuardrailResult(
                allowed=False,
                guardrail_type="output",
                reason="policy_violation",
                fallback_response=DEFAULT_OUTPUT_REFUSAL_MESSAGE,
                latency_ms=latency_ms,
            )
        else:
            result = GuardrailResult(
                allowed=True,
                guardrail_type="output",
                latency_ms=latency_ms,
            )

        self.log_guardrail_decision(result, request_id=request_id, endpoint=endpoint)
        return result

    def check_output(
        self,
        response_text: str,
        request_id: Optional[str] = None,
        endpoint: Optional[str] = None,
    ) -> GuardrailResult:
        """
        Synchronous wrapper around acheck_output.
        """
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None

        if loop and loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(
                    asyncio.run,
                    self.acheck_output(response_text, request_id=request_id, endpoint=endpoint)
                )
                return future.result()
        else:
            return asyncio.run(
                self.acheck_output(response_text, request_id=request_id, endpoint=endpoint)
            )

    async def avalidate_output_safety(
        self,
        response: GeneratedResponse,
        request_id: Optional[str] = None,
        endpoint: Optional[str] = None,
    ) -> GeneratedResponse:
        """
        Validates deterministically validated GeneratedResponse against semantic output safety policies.
        If output passes: returns response untouched.
        If output fails: returns safe fallback with grounded=False, navigation=None, source_chunk_ids=[].
        """
        guard_res = await self.acheck_output(response.answer, request_id=request_id, endpoint=endpoint)
        if not guard_res.allowed:
            return GeneratedResponse(
                answer=guard_res.fallback_response or DEFAULT_OUTPUT_REFUSAL_MESSAGE,
                navigation=None,
                grounded=False,
                source_chunk_ids=[],
            )
        return response

    def validate_output_safety(
        self,
        response: GeneratedResponse,
        request_id: Optional[str] = None,
        endpoint: Optional[str] = None,
    ) -> GeneratedResponse:
        """
        Synchronous wrapper around avalidate_output_safety.
        """
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None

        if loop and loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(
                    asyncio.run,
                    self.avalidate_output_safety(response, request_id=request_id, endpoint=endpoint)
                )
                return future.result()
        else:
            return asyncio.run(
                self.avalidate_output_safety(response, request_id=request_id, endpoint=endpoint)
            )

    def log_guardrail_decision(
        self,
        result: GuardrailResult,
        request_id: Optional[str] = None,
        endpoint: Optional[str] = None,
    ) -> None:
        """
        Observability logging adhering to Phase 11:
        Logs only metadata (request_id, guardrail type, decision, latency, reason, endpoint).
        NEVER logs full user prompts, system prompts, retrieved data, or API keys.
        """
        decision_str = "allowed" if result.allowed else "blocked"
        req_id_str = request_id or "unknown"
        endpoint_str = endpoint or "unknown"
        reason_str = result.reason or "none"

        logger.info(
            f"GUARDRAIL_EVALUATION\n"
            f"request_id={req_id_str}\n"
            f"endpoint={endpoint_str}\n"
            f"guardrail={result.guardrail_type}\n"
            f"decision={decision_str}\n"
            f"reason={reason_str}\n"
            f"latency_ms={result.latency_ms:.2f}"
        )
