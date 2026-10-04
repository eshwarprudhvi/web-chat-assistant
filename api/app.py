"""
api/app.py
==========
FastAPI Application orchestrating the WorkFlowHub RAG Knowledge Assistant pipeline
with persistent SQLite conversation memory and a 20-user-request turn limit.

Pipeline Flow:
User Request -> POST /chat -> Turn Limit Check & User Message Storage -> Dense Retriever -> ContextBuilder -> Gemini Generator -> Assistant Storage -> ChatResponse

Stateless HTTP service with CORS enabled for React frontend (http://localhost:3000).
"""

from __future__ import annotations

import logging
import os
import sys
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, List,Optional

# Ensure UTF-8 output on Windows consoles
if sys.platform == "win32":
    if hasattr(sys.stdout, "reconfigure"):
        getattr(sys.stdout, "reconfigure")(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        getattr(sys.stderr, "reconfigure")(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import json
import uuid
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from api.models import ChatRequest, ChatResponse, HealthResponse
from memory.models import Message
from memory.repository import (
    MemoryRepository,
    ConversationLimitExceededError,
    DEFAULT_MAX_CONVERSATION_TURNS,
)
from llm.exceptions import RateLimitExceededError
from rag.context_builder import ContextBuilder
from rag.generator import AnswerGenerator
from rag.query_rewrite_gate import QueryRewriteGate
from rag.query_rewriter import QueryRewriter
from rag.retriever import HybridRetriever

# Configure Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("workflowhub-api")


def resolve_rate_limit_key(http_request: Request, conversation_id: Optional[str] = None) -> str:
    """
    Resolves the rate limit identifier.
    Uses conversation_id if available; otherwise falls back to safe client IP.
    Never logs or exposes sensitive identifiers.
    """
    if conversation_id and conversation_id.strip():
        return f"conv:{conversation_id.strip()}"

    forwarded = http_request.headers.get("x-forwarded-for")
    if forwarded:
        client_ip = forwarded.split(",")[0].strip()
        if client_ip:
            return f"ip:{client_ip}"

    real_ip = http_request.headers.get("x-real-ip")
    if real_ip and real_ip.strip():
        return f"ip:{real_ip.strip()}"

    if http_request.client and http_request.client.host:
        return f"ip:{http_request.client.host}"

    return "ip:127.0.0.1"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manages reusable RAG component and SQLite memory repository lifecycles.
    Prevents expensive re-initialization of Qdrant, embeddings, BM25, and DB pools per request.
    """
    logger.info("Initializing WorkFlowHub RAG assistant and memory components...")
    app.state.retriever = HybridRetriever()
    app.state.context_builder = ContextBuilder(max_chunks=5)
    app.state.generator = AnswerGenerator()
    app.state.query_rewriter = QueryRewriter()
    app.state.query_rewrite_gate = QueryRewriteGate()
    app.state.memory_repository = MemoryRepository()
    logger.info("All RAG and memory components successfully initialized.")
    yield
    logger.info("Shutting down WorkFlowHub RAG assistant and memory components...")
    if hasattr(app.state, "retriever"):
        app.state.retriever.close()
    if hasattr(app.state, "memory_repository"):
        app.state.memory_repository.close()


app = FastAPI(
    title="WorkFlowHub AI Assistant API",
    description="Knowledge retrieval, navigation, and conversation memory API for WorkFlowHub",
    version="1.2.0",
    lifespan=lifespan,
)

# Configure CORS for local React development (http://localhost:3000)
cors_origins_env = os.getenv("CORS_ORIGINS", "http://localhost:3000")
allowed_origins = [o.strip() for o in cors_origins_env.split(",") if o.strip()]

# Security: Never combine wildcard origins with credentials
allow_credentials = False if "*" in allowed_origins else True

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=allow_credentials,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.exception_handler(RateLimitExceededError)
async def rate_limit_exception_handler(request: Request, exc: RateLimitExceededError) -> JSONResponse:
    """
    Catches RateLimitExceededError and returns consistent HTTP 429 response
    with Retry-After header.
    """
    request_id = getattr(request.state, "request_id", None) or str(uuid.uuid4())
    retry_after = getattr(exc, "retry_after", 60)
    return JSONResponse(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        content={
            "detail": {
                "code": "RATE_LIMIT_EXCEEDED",
                "message": exc.sanitized_message,
                "retry_after": retry_after,
            }
        },
        headers={
            "X-Request-ID": request_id,
            "Retry-After": str(retry_after),
        },
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Catches any unhandled internal server exceptions to prevent stack traces,
    filesystem paths, or database details from leaking to the client.
    """
    request_id = getattr(request.state, "request_id", None) or str(uuid.uuid4())
    logger.error(f"request_id={request_id} Unhandled server error on {request.method} {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected error occurred while processing your request."},
        headers={"X-Request-ID": request_id},
    )


@app.middleware("http")
async def timing_middleware(request: Request, call_next):
    """Monotonic high-resolution timer tracking request arrival through response dispatch."""
    request.state.t_request_start = time.perf_counter()
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    if hasattr(request.state, "chat_timings"):
        response.headers["X-Chat-Timings"] = json.dumps(request.state.chat_timings)
    return response


@app.get(
    "/health",
    response_model=HealthResponse,
    summary="Health Check",
    description="Liveness probe endpoint. Does not invoke RAG or database pipelines.",
    tags=["System"],
)
async def health_check() -> HealthResponse:
    """Returns 'ok' status to confirm server vitality."""
    return HealthResponse(status="ok")


@app.post(
    "/chat",
    response_model=ChatResponse,
    summary="Ask Knowledge Assistant",
    description="Orchestrates SQLite Conversation Memory, Turn Limit Enforcement, Dense retrieval, ContextBuilder, and Gemini Generator.",
    tags=["Assistant"],
)
async def chat_endpoint(request: ChatRequest, http_request: Request) -> ChatResponse:
    """
    /chat endpoint:
    1. Validates query message and conversation_id.
    2. Verifies existing conversation session or creates a new conversation in SQLite.
    3. Atomically checks turn limit and stores user message BEFORE RAG or LLM operations.
       If user turn count >= 20, returns HTTP 429 Too Many Requests without consuming resources.
    4. Retrieves recent conversation history.
    5. Executes query reformulation (if follow-up question).
    6. Generates query embeddings & dense vector search in Qdrant.
    7. Builds structured LLM context.
    8. Generates grounded answer and navigation target.
    9. Persists assistant answer to SQLite.
    10. Returns structured ChatResponse with conversation_id, turn_count, remaining_turns, and timing metrics.
    """
    t_endpoint_start = time.perf_counter()
    t_request_start = getattr(http_request.state, "t_request_start", t_endpoint_start)
    request_id = getattr(http_request.state, "request_id", None) or str(uuid.uuid4())
    http_request.state.request_id = request_id
    validation_ms = max(0.0, (t_endpoint_start - t_request_start) * 1000.0)

    try:
        retriever: HybridRetriever = app.state.retriever
        context_builder: ContextBuilder = app.state.context_builder
        generator: AnswerGenerator = app.state.generator
        query_rewriter: QueryRewriter = app.state.query_rewriter
        query_rewrite_gate: QueryRewriteGate = app.state.query_rewrite_gate
        memory_repo: MemoryRepository = app.state.memory_repository

        # 1. Conversation Session: Verify existing or generate new
        t_history_start = time.perf_counter()
        conv_id = request.conversation_id
        if conv_id:
            conversation = memory_repo.get_conversation(conv_id)
            if conversation is None:
                history_ms = (time.perf_counter() - t_history_start) * 1000.0
                total_ms = (time.perf_counter() - t_request_start) * 1000.0
                http_request.state.chat_timings = {
                    "request_id": request_id,
                    "total_ms": round(total_ms, 2),
                    "validation_ms": round(validation_ms, 2),
                    "history_ms": round(history_ms, 2),
                    "gate_ms": 0.0,
                    "query_rewrite_ms": 0.0,
                    "embedding_ms": 0.0,
                    "retrieval_ms": 0.0,
                    "context_ms": 0.0,
                    "generation_ms": 0.0,
                    "other_ms": 0.0,
                    "gate_decision": False,
                    "rewriter_executed": False,
                    "used_history": False,
                    "generation_skipped": True,
                    "generation_input_chars": 0,
                    "system_prompt_chars": 0,
                    "user_query_chars": len(request.message) if hasattr(request, "message") else 0,
                    "history_chars": 0,
                    "website_context_chars": 0,
                    "retrieved_chunks": 0,
                    "generation_output_chars": 0,
                    "structured_output_chars": None,
                    "input_tokens": None,
                    "output_tokens": None,
                    "total_tokens": None,
                }
                logger.info(
                    "CHAT_LATENCY\n"
                    f"request_id={request_id}\n"
                    f"total_ms={total_ms:.2f}\n"
                    f"validation_ms={validation_ms:.2f}\n"
                    f"history_ms={history_ms:.2f}\n"
                    "gate_ms=0.00\n"
                    "query_rewrite_ms=0.00\n"
                    "embedding_ms=0.00\n"
                    "retrieval_ms=0.00\n"
                    "context_ms=0.00\n"
                    "generation_ms=0.00\n"
                    "other_ms=0.00\n"
                    "gate_decision=false\n"
                    "rewriter_executed=false\n"
                    "used_history=false\n"
                    "generation_skipped=true (reason=CONVERSATION_NOT_FOUND)\n"
                    "generation_input_chars=0\n"
                    "system_prompt_chars=0\n"
                    f"user_query_chars={len(request.message) if hasattr(request, 'message') else 0}\n"
                    "history_chars=0\n"
                    "website_context_chars=0\n"
                    "retrieved_chunks=0\n"
                    "generation_output_chars=0\n"
                    "structured_output_chars=null\n"
                    "input_tokens=null\n"
                    "output_tokens=null\n"
                    "total_tokens=null"
                )
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Conversation '{conv_id}' not found.",
                )
        else:
            conversation = memory_repo.create_conversation()
            conv_id = conversation.conversation_id

        # 1.5 Rate Limiting Check (Before RAG retrieval, Qdrant vector search, or LLM invocation)
        limiter_key = resolve_rate_limit_key(http_request, conv_id)
        gateway = getattr(generator, "gateway", None)
        if gateway is not None and getattr(gateway, "rate_limiter", None) is not None:
            rate_res = gateway.rate_limiter.allow(limiter_key)
            if not rate_res.allowed:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail={
                        "code": "RATE_LIMIT_EXCEEDED",
                        "message": f"Rate limit of {rate_res.limit} requests per {int(rate_res.window_seconds)}s exceeded. Please retry in {rate_res.retry_after}s.",
                        "retry_after": rate_res.retry_after,
                    },
                    headers={"Retry-After": str(rate_res.retry_after)},
                )

        # 2. Check conversation turn limit and atomically store incoming user message
        max_turns = int(os.getenv("MAX_CONVERSATION_TURNS", str(DEFAULT_MAX_CONVERSATION_TURNS)))
        try:
            user_msg, turn_count, remaining_turns = memory_repo.try_add_user_message(
                conv_id,
                content=request.message,
                max_turns=max_turns,
            )
        except ConversationLimitExceededError:
            history_ms = (time.perf_counter() - t_history_start) * 1000.0
            total_ms = (time.perf_counter() - t_request_start) * 1000.0
            http_request.state.chat_timings = {
                "request_id": request_id,
                "total_ms": round(total_ms, 2),
                "validation_ms": round(validation_ms, 2),
                "history_ms": round(history_ms, 2),
                "gate_ms": 0.0,
                "query_rewrite_ms": 0.0,
                "embedding_ms": 0.0,
                "retrieval_ms": 0.0,
                "context_ms": 0.0,
                "generation_ms": 0.0,
                "other_ms": 0.0,
                "gate_decision": False,
                "rewriter_executed": False,
                "used_history": False,
                "generation_skipped": True,
                "generation_input_chars": 0,
                "system_prompt_chars": 0,
                "user_query_chars": len(request.message) if hasattr(request, "message") else 0,
                "history_chars": 0,
                "website_context_chars": 0,
                "retrieved_chunks": 0,
                "generation_output_chars": 0,
                "structured_output_chars": None,
                "input_tokens": None,
                "output_tokens": None,
                "total_tokens": None,
            }
            logger.info(
                "CHAT_LATENCY\n"
                f"request_id={request_id}\n"
                f"total_ms={total_ms:.2f}\n"
                f"validation_ms={validation_ms:.2f}\n"
                f"history_ms={history_ms:.2f}\n"
                "gate_ms=0.00\n"
                "query_rewrite_ms=0.00\n"
                "embedding_ms=0.00\n"
                "retrieval_ms=0.00\n"
                "context_ms=0.00\n"
                "generation_ms=0.00\n"
                "other_ms=0.00\n"
                "gate_decision=false\n"
                "rewriter_executed=false\n"
                "used_history=false\n"
                "generation_skipped=true (reason=CONVERSATION_LIMIT_REACHED)\n"
                "generation_input_chars=0\n"
                "system_prompt_chars=0\n"
                f"user_query_chars={len(request.message) if hasattr(request, 'message') else 0}\n"
                "history_chars=0\n"
                "website_context_chars=0\n"
                "retrieved_chunks=0\n"
                "generation_output_chars=0\n"
                "structured_output_chars=null\n"
                "input_tokens=null\n"
                "output_tokens=null\n"
                "total_tokens=null"
            )
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail={
                    "code": "CONVERSATION_LIMIT_REACHED",
                    "message": f"This conversation has reached the maximum of {max_turns} requests. Please start a new conversation.",
                },
            )

        # 3. Retrieve recent conversation history (excluding the current user message just inserted)
        max_history = int(os.getenv("MAX_RECENT_MESSAGES", "20"))
        conversation_history = memory_repo.get_messages(conv_id, limit=max_history)
        previous_history: List[Message] = conversation_history[:-1] if conversation_history else []
        history_ms = (time.perf_counter() - t_history_start) * 1000.0

        # 4. Conditional Query Rewriting Gate & Execution
        t_gate_start = time.perf_counter()
        has_history = len(previous_history) > 0
        should_rewrite = query_rewrite_gate.should_rewrite(request.message, has_history=has_history)
        gate_ms = (time.perf_counter() - t_gate_start) * 1000.0

        if should_rewrite:
            t_rewrite_start = time.perf_counter()
            rewritten = query_rewriter.rewrite(request.message, history=previous_history)
            search_query = rewritten.rewritten_query
            query_rewrite_ms = (time.perf_counter() - t_rewrite_start) * 1000.0
            used_history = rewritten.used_history
            rewriter_executed = True
        else:
            search_query = request.message
            query_rewrite_ms = 0.0
            used_history = False
            rewriter_executed = False

        # 5. Embedding Generation (Isolated Monotonic Measurement)
        t_embed_start = time.perf_counter()
        query_vector = retriever.embeddings.embed_query(search_query)
        embedding_ms = (time.perf_counter() - t_embed_start) * 1000.0

        # 6. Dense Retrieval (Qdrant Vector Similarity Search)
        t_retrieval_start = time.perf_counter()
        results = retriever.search(search_query, mode="dense", top_k=5, query_vector=query_vector)
        retrieval_ms = (time.perf_counter() - t_retrieval_start) * 1000.0

        # 7. Context Construction
        t_context_start = time.perf_counter()
        context = context_builder.build(results, query=search_query)
        context_ms = (time.perf_counter() - t_context_start) * 1000.0

        # 8. Gemini Generation (incorporating conversation context while website context is authoritative)
        t_gen_start = time.perf_counter()
        response = generator.generate(
            query=request.message,
            context=context,
            history=previous_history,
            rate_limit_acquired=True,
        )
        generation_ms = (time.perf_counter() - t_gen_start) * 1000.0
        raw_metrics = getattr(generator, "last_generation_metrics", None)
        gen_metrics = raw_metrics if isinstance(raw_metrics, dict) else {}

        gen_input_chars = int(gen_metrics.get("generation_input_chars", 0))
        sys_prompt_chars = int(gen_metrics.get("system_prompt_chars", 0))
        user_query_chars = int(gen_metrics.get("user_query_chars", len(request.message)))
        history_chars = int(gen_metrics.get("history_chars", 0))
        web_context_chars = int(gen_metrics.get("website_context_chars", len(context.context_text) if context else 0))
        retrieved_chunks = int(gen_metrics.get("retrieved_chunks", context.num_sources if context else 0))
        gen_output_chars = int(gen_metrics.get("generation_output_chars", len(response.answer) if response else 0))
        structured_output_chars = gen_metrics.get("structured_output_chars", None)
        if structured_output_chars is not None:
            try:
                structured_output_chars = int(structured_output_chars)
            except (ValueError, TypeError):
                structured_output_chars = None
        input_tokens = gen_metrics.get("input_tokens", None)
        if input_tokens is not None:
            try:
                input_tokens = int(input_tokens)
            except (ValueError, TypeError):
                input_tokens = None
        output_tokens = gen_metrics.get("output_tokens", None)
        if output_tokens is not None:
            try:
                output_tokens = int(output_tokens)
            except (ValueError, TypeError):
                output_tokens = None
        total_tokens = gen_metrics.get("total_tokens", None)
        if total_tokens is not None:
            try:
                total_tokens = int(total_tokens)
            except (ValueError, TypeError):
                total_tokens = None

        # 9. Other / Response processing & storage in SQLite
        t_other_start = time.perf_counter()
        memory_repo.add_message(conv_id, role="assistant", content=response.answer)
        chat_response = ChatResponse(
            conversation_id=conv_id,
            turn_count=turn_count,
            remaining_turns=remaining_turns,
            answer=response.answer,
            navigation=response.navigation,
            grounded=response.grounded,
            source_chunk_ids=response.source_chunk_ids,
        )
        other_ms = (time.perf_counter() - t_other_start) * 1000.0

        total_ms = (time.perf_counter() - t_request_start) * 1000.0

        http_request.state.chat_timings = {
            "request_id": request_id,
            "total_ms": round(total_ms, 2),
            "validation_ms": round(validation_ms, 2),
            "history_ms": round(history_ms, 2),
            "gate_ms": round(gate_ms, 2),
            "query_rewrite_ms": round(query_rewrite_ms, 2),
            "embedding_ms": round(embedding_ms, 2),
            "retrieval_ms": round(retrieval_ms, 2),
            "context_ms": round(context_ms, 2),
            "generation_ms": round(generation_ms, 2),
            "other_ms": round(other_ms, 2),
            "gate_decision": should_rewrite,
            "rewriter_executed": rewriter_executed,
            "used_history": used_history,
            "generation_skipped": False,
            "generation_input_chars": gen_input_chars,
            "system_prompt_chars": sys_prompt_chars,
            "user_query_chars": user_query_chars,
            "history_chars": history_chars,
            "website_context_chars": web_context_chars,
            "retrieved_chunks": retrieved_chunks,
            "generation_output_chars": gen_output_chars,
            "structured_output_chars": structured_output_chars,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
        }

        tokens_log = (
            f"input_tokens={input_tokens if input_tokens is not None else 'null'}\n"
            f"output_tokens={output_tokens if output_tokens is not None else 'null'}\n"
            f"total_tokens={total_tokens if total_tokens is not None else 'null'}"
        )
        logger.info(
            "CHAT_LATENCY\n"
            f"request_id={request_id}\n"
            f"total_ms={total_ms:.2f}\n"
            f"validation_ms={validation_ms:.2f}\n"
            f"history_ms={history_ms:.2f}\n"
            f"gate_ms={gate_ms:.2f}\n"
            f"query_rewrite_ms={query_rewrite_ms:.2f}\n"
            f"embedding_ms={embedding_ms:.2f}\n"
            f"retrieval_ms={retrieval_ms:.2f}\n"
            f"context_ms={context_ms:.2f}\n"
            f"generation_ms={generation_ms:.2f}\n"
            f"other_ms={other_ms:.2f}\n"
            f"gate_decision={str(should_rewrite).lower()}\n"
            f"rewriter_executed={str(rewriter_executed).lower()}\n"
            f"used_history={str(used_history).lower()}\n"
            "generation_skipped=false\n"
            f"generation_input_chars={gen_input_chars}\n"
            f"system_prompt_chars={sys_prompt_chars}\n"
            f"user_query_chars={user_query_chars}\n"
            f"history_chars={history_chars}\n"
            f"website_context_chars={web_context_chars}\n"
            f"retrieved_chunks={retrieved_chunks}\n"
            f"generation_output_chars={gen_output_chars}\n"
            f"structured_output_chars={structured_output_chars if structured_output_chars is not None else 'null'}\n"
            f"{tokens_log}"
        )

        return chat_response

    except HTTPException:
        # Re-raise explicit HTTP exceptions (e.g. 404 for invalid conversation, 429 for turn limit)
        raise
    except Exception as exc:
        # Secure logging without exposing keys, sensitive data, or leaking stack trace to client
        logger.error(f"request_id={request_id} Error processing chat request: {exc}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while processing your request.",
        )


@app.post(
    "/chat/stream",
    summary="Ask Knowledge Assistant with Streaming (SSE)",
    description="Streams answer tokens as Server-Sent Events (SSE) and yields final structured response metadata upon completion.",
    tags=["Assistant"],
)
async def chat_stream_endpoint(request: ChatRequest, http_request: Request):
    """
    /chat/stream endpoint:
    1. Validates query message and conversation_id.
    2. Verifies existing conversation session or creates a new conversation in SQLite.
    3. Atomically checks turn limit and stores user message BEFORE RAG or LLM operations.
       If user turn count >= 20, returns HTTP 429 Too Many Requests without consuming resources.
    4. Retrieves recent conversation history.
    5. Executes conditional query rewriting via QueryRewriteGate.
    6. Generates query embeddings & dense vector search in Qdrant.
    7. Builds structured LLM context.
    8. Streams response chunks via SSE:
       - event: start (conversation_id, turn_count, remaining_turns)
       - event: token (progressive answer text chunks)
       - event: complete (final answer, navigation, grounded, source_chunk_ids)
       - event: error (on generation failure)
    9. Persists assistant message to SQLite ONLY upon successful completion.
    """
    t_endpoint_start = time.perf_counter()
    t_request_start = getattr(http_request.state, "t_request_start", t_endpoint_start)
    request_id = getattr(http_request.state, "request_id", None) or str(uuid.uuid4())
    http_request.state.request_id = request_id
    validation_ms = max(0.0, (t_endpoint_start - t_request_start) * 1000.0)

    try:
        retriever: HybridRetriever = app.state.retriever
        context_builder: ContextBuilder = app.state.context_builder
        generator: AnswerGenerator = app.state.generator
        query_rewriter: QueryRewriter = app.state.query_rewriter
        query_rewrite_gate: QueryRewriteGate = app.state.query_rewrite_gate
        memory_repo: MemoryRepository = app.state.memory_repository

        # 1. Conversation Session: Verify existing or generate new
        t_history_start = time.perf_counter()
        conv_id = request.conversation_id
        if conv_id:
            conversation = memory_repo.get_conversation(conv_id)
            if conversation is None:
                history_ms = (time.perf_counter() - t_history_start) * 1000.0
                total_ms = (time.perf_counter() - t_request_start) * 1000.0
                logger.info(
                    "CHAT_STREAM_LATENCY\n"
                    f"request_id={request_id}\n"
                    f"total_ms={total_ms:.2f}\n"
                    f"validation_ms={validation_ms:.2f}\n"
                    f"history_ms={history_ms:.2f}\n"
                    "generation_skipped=true (reason=CONVERSATION_NOT_FOUND)"
                )
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Conversation '{conv_id}' not found.",
                )
        else:
            conversation = memory_repo.create_conversation()
            conv_id = conversation.conversation_id

        # 1.5 Rate Limiting Check (Before RAG retrieval, Qdrant search, and SSE stream creation)
        limiter_key = resolve_rate_limit_key(http_request, conv_id)
        gateway = getattr(generator, "gateway", None)
        if gateway is not None and getattr(gateway, "rate_limiter", None) is not None:
            rate_res = gateway.rate_limiter.allow(limiter_key)
            if not rate_res.allowed:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail={
                        "code": "RATE_LIMIT_EXCEEDED",
                        "message": f"Rate limit of {rate_res.limit} requests per {int(rate_res.window_seconds)}s exceeded. Please retry in {rate_res.retry_after}s.",
                        "retry_after": rate_res.retry_after,
                    },
                    headers={"Retry-After": str(rate_res.retry_after)},
                )

        # 2. Check conversation turn limit and atomically store incoming user message
        max_turns = int(os.getenv("MAX_CONVERSATION_TURNS", str(DEFAULT_MAX_CONVERSATION_TURNS)))
        try:
            user_msg, turn_count, remaining_turns = memory_repo.try_add_user_message(
                conv_id,
                content=request.message,
                max_turns=max_turns,
            )
        except ConversationLimitExceededError:
            history_ms = (time.perf_counter() - t_history_start) * 1000.0
            total_ms = (time.perf_counter() - t_request_start) * 1000.0
            logger.info(
                "CHAT_STREAM_LATENCY\n"
                f"request_id={request_id}\n"
                f"total_ms={total_ms:.2f}\n"
                f"validation_ms={validation_ms:.2f}\n"
                f"history_ms={history_ms:.2f}\n"
                "generation_skipped=true (reason=CONVERSATION_LIMIT_REACHED)"
            )
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail={
                    "code": "CONVERSATION_LIMIT_REACHED",
                    "message": f"This conversation has reached the maximum of {max_turns} requests. Please start a new conversation.",
                },
            )

        # 3. Retrieve recent conversation history (excluding the current user message just inserted)
        max_history = int(os.getenv("MAX_RECENT_MESSAGES", "20"))
        conversation_history = memory_repo.get_messages(conv_id, limit=max_history)
        previous_history: List[Message] = conversation_history[:-1] if conversation_history else []
        history_ms = (time.perf_counter() - t_history_start) * 1000.0

        # 4. Conditional Query Rewriting Gate & Execution
        t_gate_start = time.perf_counter()
        has_history = len(previous_history) > 0
        should_rewrite = query_rewrite_gate.should_rewrite(request.message, has_history=has_history)
        gate_ms = (time.perf_counter() - t_gate_start) * 1000.0

        if should_rewrite:
            t_rewrite_start = time.perf_counter()
            rewritten = query_rewriter.rewrite(request.message, history=previous_history)
            search_query = rewritten.rewritten_query
            query_rewrite_ms = (time.perf_counter() - t_rewrite_start) * 1000.0
            used_history = rewritten.used_history
            rewriter_executed = True
        else:
            search_query = request.message
            query_rewrite_ms = 0.0
            used_history = False
            rewriter_executed = False

        # 5. Embedding Generation (Isolated Monotonic Measurement)
        t_embed_start = time.perf_counter()
        query_vector = retriever.embeddings.embed_query(search_query)
        embedding_ms = (time.perf_counter() - t_embed_start) * 1000.0

        # 6. Dense Retrieval (Qdrant Vector Similarity Search)
        t_retrieval_start = time.perf_counter()
        results = retriever.search(search_query, mode="dense", top_k=5, query_vector=query_vector)
        retrieval_ms = (time.perf_counter() - t_retrieval_start) * 1000.0

        # 7. Context Construction
        t_context_start = time.perf_counter()
        context = context_builder.build(results, query=search_query)
        context_ms = (time.perf_counter() - t_context_start) * 1000.0

        async def sse_event_stream():
            t_stream_start = time.perf_counter()
            ttft_recorded = False
            time_to_first_token_ms = 0.0
            streamed_chars = 0
            final_response_obj = None

            try:
                # 1. Send start event
                start_payload = {
                    "request_id": request_id,
                    "conversation_id": conv_id,
                    "turn_count": turn_count,
                    "remaining_turns": remaining_turns,
                }
                yield f"event: start\ndata: {json.dumps(start_payload)}\n\n"

                # 2. Iterate async stream from generator
                async for event_type, payload in generator.agenerate_stream(
                    query=request.message,
                    context=context,
                    history=previous_history,
                    rate_limit_acquired=True,
                ):
                    if event_type == "token":
                        if not ttft_recorded:
                            time_to_first_token_ms = (time.perf_counter() - t_stream_start) * 1000.0
                            ttft_recorded = True
                        streamed_chars += len(payload)
                        token_payload = {"text": payload}
                        yield f"event: token\ndata: {json.dumps(token_payload)}\n\n"

                    elif event_type == "complete":
                        final_response_obj = payload
                        generation_stream_ms = (time.perf_counter() - t_stream_start) * 1000.0
                        total_request_ms = (time.perf_counter() - t_request_start) * 1000.0

                        if not ttft_recorded:
                            time_to_first_token_ms = generation_stream_ms

                        # Persist assistant message ONLY upon successful completion
                        memory_repo.add_message(conv_id, role="assistant", content=final_response_obj.answer)

                        # Extract metrics
                        gen_metrics = getattr(generator, "last_generation_metrics", {}) or {}
                        input_tokens = gen_metrics.get("input_tokens")
                        output_tokens = gen_metrics.get("output_tokens")
                        total_tokens = gen_metrics.get("total_tokens")

                        # Log latency
                        logger.info(
                            "CHAT_STREAM_LATENCY\n"
                            f"request_id={request_id}\n"
                            f"time_to_first_token_ms={time_to_first_token_ms:.2f}\n"
                            f"generation_stream_ms={generation_stream_ms:.2f}\n"
                            f"total_request_ms={total_request_ms:.2f}\n"
                            f"streamed_output_chars={streamed_chars}\n"
                            f"input_tokens={input_tokens if input_tokens is not None else 'null'}\n"
                            f"output_tokens={output_tokens if output_tokens is not None else 'null'}\n"
                            f"total_tokens={total_tokens if total_tokens is not None else 'null'}"
                        )

                        complete_payload = {
                            "request_id": request_id,
                            "conversation_id": conv_id,
                            "turn_count": turn_count,
                            "remaining_turns": remaining_turns,
                            "answer": final_response_obj.answer,
                            "navigation": final_response_obj.navigation.model_dump() if final_response_obj.navigation else None,
                            "grounded": final_response_obj.grounded,
                            "source_chunk_ids": final_response_obj.source_chunk_ids,
                        }
                        yield f"event: complete\ndata: {json.dumps(complete_payload)}\n\n"

            except Exception as exc:
                logger.error(f"request_id={request_id} Error during streaming generation: {exc}", exc_info=True)
                err_payload = {
                    "code": "STREAM_GENERATION_ERROR",
                    "message": "An error occurred while generating the response.",
                }
                yield f"event: error\ndata: {json.dumps(err_payload)}\n\n"

        return StreamingResponse(
            sse_event_stream(),
            media_type="text/event-stream",
            headers={
                "X-Request-ID": request_id,
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )

    except HTTPException:
        # Re-raise explicit HTTP exceptions (e.g. 404 for invalid conversation, 429 for turn limit)
        raise
    except Exception as exc:
        logger.error(f"request_id={request_id} Error initializing chat stream request: {exc}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while processing your request.",
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api.app:app", host="0.0.0.0", port=8000, reload=True)
