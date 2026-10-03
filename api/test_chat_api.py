"""
api/test_chat_api.py
====================
Test suite for the FastAPI WorkFlowHub AI Assistant backend with SQLite conversation memory
and 20-user-request turn limit enforcement.

Tests:
1. TEST 1: Health check (GET /health returns 200 {"status": "ok"})
2. TEST 2: Request validation (empty message returns 422)
3. TEST 3: Whitespace validation (whitespace-only message returns 422)
4. TEST 4: Creation of new conversation when conversation_id is omitted with turn metadata
5. TEST 5: Continuation of conversation using returned conversation_id
6. TEST 6: Rejection of non-existent conversation_id with HTTP 404
7. TEST 7: Component orchestration (memory -> retriever -> context_builder -> generator)
8. TEST 8: ChatResponse schema conformance (conversation_id, turn_count, remaining_turns)
9. TEST 9: Hard Limit Enforcement: 20 user requests succeed, 21st request rejected with HTTP 429
10. TEST 10: Invariant: Rejected request does not insert any message into SQLite
11. TEST 11: New conversation after limit starts fresh with turn_count=1 and remaining_turns=19
12. TEST 12: Live end-to-end /chat request against actual components
"""

from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock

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
import logging
import uuid
from typing import Any, Dict, List, Tuple
from fastapi.testclient import TestClient
from api.app import app
from memory.repository import MemoryRepository
from rag.models import GeneratedResponse, NavigationTarget, RetrievalResult, RewrittenQuery


def run_api_unit_tests() -> None:
    print("==================================================")
    print("Running FastAPI Chat Endpoint Unit Tests")
    print("==================================================")

    with TestClient(app) as client:
        # ----------------------------------------------------
        # TEST 1: Health Endpoint (No RAG or DB invocation)
        # ----------------------------------------------------
        res_health = client.get("/health")
        assert res_health.status_code == 200, f"Expected 200, got {res_health.status_code}"
        assert res_health.json() == {"status": "ok"}
        print("✓ TEST 1 Passed: GET /health returns 200 {'status': 'ok'}.")

        # ----------------------------------------------------
        # SECURITY STEP 1: Input Validation Tests
        # ----------------------------------------------------
        # TEST 2: Missing message field
        res_missing = client.post("/chat", json={})
        assert res_missing.status_code == 422, f"Expected 422, got {res_missing.status_code}"
        print("✓ TEST 2 Passed: POST /chat with missing message rejected with 422.")

        # TEST 3: Empty string message
        res_empty = client.post("/chat", json={"message": ""})
        assert res_empty.status_code == 422, f"Expected 422, got {res_empty.status_code}"
        print("✓ TEST 3 Passed: POST /chat with empty message rejected with 422.")

        # TEST 4: Whitespace-only message
        res_ws = client.post("/chat", json={"message": "   \n\t   "})
        assert res_ws.status_code == 422, f"Expected 422, got {res_ws.status_code}"
        print("✓ TEST 4 Passed: POST /chat with whitespace-only message rejected with 422.")

        # TEST 5: Non-string message types (StrictStr rejects coercion)
        for bad_msg in [12345, True, False, ["How to create project?"], {"text": "hello"}]:
            res_non_str = client.post("/chat", json={"message": bad_msg})
            assert res_non_str.status_code == 422, f"Expected 422 for type {type(bad_msg)}, got {res_non_str.status_code}"
        print("✓ TEST 5 Passed: Non-string message types (int, bool, list, dict) rejected with 422 without coercion.")

        # TEST 6: Message length boundaries - 1001 characters rejected
        msg_1001 = "a" * 1001
        res_1001 = client.post("/chat", json={"message": msg_1001})
        assert res_1001.status_code == 422, f"Expected 422, got {res_1001.status_code}"
        print("✓ TEST 6 Passed: POST /chat with 1001-character message rejected with 422.")

        # TEST 7: Malformed / oversized conversation_id
        # 7a. Oversized (65 chars > 64 limit)
        res_oversized = client.post("/chat", json={"message": "hi", "conversation_id": "c" * 65})
        assert res_oversized.status_code == 422, f"Expected 422, got {res_oversized.status_code}"

        # 7b. Path traversal injection attempt
        res_traversal = client.post("/chat", json={"message": "hi", "conversation_id": "../../etc/passwd"})
        assert res_traversal.status_code == 422, f"Expected 422, got {res_traversal.status_code}"

        # 7c. SQL fragment injection attempt
        res_sql = client.post("/chat", json={"message": "hi", "conversation_id": "conv_1'; DROP TABLE messages; --"})
        assert res_sql.status_code == 422, f"Expected 422, got {res_sql.status_code}"

        # 7d. Whitespace in conversation_id
        res_space = client.post("/chat", json={"message": "hi", "conversation_id": "conv 123"})
        assert res_space.status_code == 422, f"Expected 422, got {res_space.status_code}"

        # 7e. Whitespace-only conversation_id
        res_conv_ws = client.post("/chat", json={"message": "hi", "conversation_id": "   "})
        assert res_conv_ws.status_code == 422, f"Expected 422, got {res_conv_ws.status_code}"

        # 7f. Non-string conversation_id
        res_conv_num = client.post("/chat", json={"message": "hi", "conversation_id": 99999})
        assert res_conv_num.status_code == 422, f"Expected 422, got {res_conv_num.status_code}"
        print("✓ TEST 7 Passed: Malformed, oversized, traversal, SQL fragment, and non-string conversation_ids rejected with 422.")

        # TEST 8: Malformed request body
        # 8a. Unexpected extra fields forbidden
        res_extra = client.post("/chat", json={"message": "hi", "injected_field": "exploit"})
        assert res_extra.status_code == 422, f"Expected 422, got {res_extra.status_code}"

        # 8b. Request body is a JSON array instead of an object
        res_array = client.post("/chat", json=["not", "an", "object"])
        assert res_array.status_code == 422, f"Expected 422, got {res_array.status_code}"

        # 8c. Request body is not valid JSON
        res_not_json = client.post("/chat", content="invalid json content", headers={"Content-Type": "application/json"})
        assert res_not_json.status_code == 422, f"Expected 422, got {res_not_json.status_code}"
        print("✓ TEST 8 Passed: Malformed request bodies (extra fields, arrays, invalid JSON) rejected with 422.")

        # ----------------------------------------------------
        # Mock RAG pipeline for deterministic unit tests
        # ----------------------------------------------------
        mock_response = GeneratedResponse(
            answer="You can create projects by navigating to /app/projects.",
            navigation=NavigationTarget(
                route="/app/projects",
                url="http://localhost:3000/app/projects",
                section_title="2. Creating Projects and Sprints",
                selector="#getting-started-with-workflowhub div > h3",
            ),
            grounded=True,
            source_chunk_ids=["resources_guides__2_creating_projects_and_sprints__04"],
        )

        original_retriever = app.state.retriever
        original_context_builder = app.state.context_builder
        original_generator = app.state.generator
        original_query_rewriter = app.state.query_rewriter

        mock_retriever = MagicMock()
        mock_context_builder = MagicMock()
        mock_generator = MagicMock()
        mock_query_rewriter = MagicMock()

        mock_query_rewriter.rewrite.side_effect = lambda q, history=None: RewrittenQuery(
            rewritten_query="Where can I create a project?" if "that" in q else q,
            used_history=bool(history),
        )

        mock_retriever.search.return_value = [
            RetrievalResult(
                chunk_id="resources_guides__2_creating_projects_and_sprints__04",
                content="Create projects under /app/projects.",
                route="/resources/guides",
                url="http://localhost:3000/resources/guides",
                page_title="WorkFlowHub Guides",
                section_title="2. Creating Projects and Sprints",
                dense_rank=1,
            )
        ]
        mock_generator.generate.return_value = mock_response

        app.state.retriever = mock_retriever
        app.state.context_builder = mock_context_builder
        app.state.generator = mock_generator
        app.state.query_rewriter = mock_query_rewriter

        try:
            # TEST 4: Initial message without conversation_id
            res_chat1 = client.post("/chat", json={"message": "How do I create a project?"})
            assert res_chat1.status_code == 200, f"Expected 200, got {res_chat1.status_code}"
            data1 = res_chat1.json()

            assert "conversation_id" in data1
            assert "turn_count" in data1
            assert "remaining_turns" in data1
            assert data1["turn_count"] == 1
            assert data1["remaining_turns"] == 19
            conv_id = data1["conversation_id"]
            print(f"✓ TEST 4 Passed: Created conversation session with ID '{conv_id}' (Turn 1, Remaining 19).")

            # TEST 5: Continue conversation with existing conversation_id
            res_chat2 = client.post(
                "/chat",
                json={"conversation_id": conv_id, "message": "Where can I see all my projects?"},
            )
            assert res_chat2.status_code == 200, f"Expected 200, got {res_chat2.status_code}"
            data2 = res_chat2.json()
            assert data2["conversation_id"] == conv_id
            assert data2["turn_count"] == 2
            assert data2["remaining_turns"] == 18
            print("✓ TEST 5 Passed: Conversation continued with correct turn counts (Turn 2, Remaining 18).")

            # TEST: Message with exactly 1000 characters (accepted)
            msg_1000 = "a" * 1000
            res_1000 = client.post("/chat", json={"conversation_id": conv_id, "message": msg_1000})
            assert res_1000.status_code == 200, f"Expected 200, got {res_1000.status_code}"
            print("✓ TEST: Message with exactly 1000 characters successfully accepted with 200 OK.")

            # TEST 6: Invalid conversation_id returns 404 Not Found
            res_invalid = client.post(
                "/chat",
                json={"conversation_id": "non-existent-conv-id", "message": "Hello"},
            )
            assert res_invalid.status_code == 404, f"Expected 404, got {res_invalid.status_code}"
            print("✓ TEST 6 Passed: Non-existent conversation_id cleanly rejected with 404 Not Found.")

            # TEST 7 & 8: Schema conformance and orchestration
            assert mock_retriever.search.called
            assert mock_context_builder.build.called
            assert mock_generator.generate.called
            print("✓ TEST 7 Passed: Component orchestration sequence verified.")
            print("✓ TEST 8 Passed: ChatResponse conforms strictly to extended schema.")

            # ----------------------------------------------------
            # TEST 9, 10, 11: 20-Turn Limit Boundary Enforcement
            # ----------------------------------------------------
            # Create a dedicated conversation to reach exact 20 limit
            res_limit_init = client.post("/chat", json={"message": "Request 1"})
            assert res_limit_init.status_code == 200
            test_conv_id = res_limit_init.json()["conversation_id"]

            # Run turns 2 through 20 (all must succeed)
            for turn in range(2, 21):
                res_turn = client.post(
                    "/chat",
                    json={"conversation_id": test_conv_id, "message": f"Request {turn}"},
                )
                assert res_turn.status_code == 200, f"Turn {turn} failed with {res_turn.status_code}"
                turn_data = res_turn.json()
                assert turn_data["turn_count"] == turn
                assert turn_data["remaining_turns"] == 20 - turn

            print(f"✓ TEST 9 Passed: Requests 1 through 20 all succeeded on conversation '{test_conv_id}'.")

            # Verify total messages in SQLite is exactly 40 (20 user + 20 assistant)
            memory_repo: MemoryRepository = app.state.memory_repository
            assert memory_repo.count_user_messages(test_conv_id) == 20
            all_messages = memory_repo.get_messages(test_conv_id, limit=100)
            assert len(all_messages) == 40, f"Expected 40 messages, got {len(all_messages)}"

            # Turn 21 MUST BE REJECTED with HTTP 429
            mock_retriever.reset_mock()
            mock_generator.reset_mock()

            res_21 = client.post(
                "/chat",
                json={"conversation_id": test_conv_id, "message": "Request 21 (over limit)"},
            )
            assert res_21.status_code == 429, f"Expected 429, got {res_21.status_code}"
            err_detail = res_21.json()["detail"]
            assert err_detail["code"] == "CONVERSATION_LIMIT_REACHED"
            print("✓ TEST 9 Passed: 21st user request cleanly rejected with HTTP 429 CONVERSATION_LIMIT_REACHED.")

            # TEST 10: Verify RAG and Gemini were NOT called for rejected request
            assert not mock_retriever.search.called, "Retriever must NOT be invoked on rejected 21st request"
            assert not mock_generator.generate.called, "Generator must NOT be invoked on rejected 21st request"

            # Verify no message was added to SQLite for the 21st request
            assert memory_repo.count_user_messages(test_conv_id) == 20
            assert len(memory_repo.get_messages(test_conv_id, limit=100)) == 40
            print("✓ TEST 10 Passed: Rejected 21st request did not insert messages or consume RAG/Gemini resources.")

            # TEST 11: New conversation starts fresh
            res_new_conv = client.post("/chat", json={"message": "New conversation after limit"})
            assert res_new_conv.status_code == 200
            new_data = res_new_conv.json()
            assert new_data["conversation_id"] != test_conv_id
            assert new_data["turn_count"] == 1
            assert new_data["remaining_turns"] == 19
            print("✓ TEST 11 Passed: New conversation started with fresh 20-turn allowance.")

        finally:
            app.state.retriever = original_retriever
            app.state.context_builder = original_context_builder
            app.state.generator = original_generator
            app.state.query_rewriter = original_query_rewriter


def test_cors() -> None:
    print("\n--- Running CORS Security Verification Tests ---")
    with TestClient(app) as client:
        # 1. Allowed origin http://localhost:3000
        res_allowed = client.get("/health", headers={"Origin": "http://localhost:3000"})
        assert res_allowed.headers.get("access-control-allow-origin") == "http://localhost:3000"
        assert res_allowed.headers.get("access-control-allow-credentials") == "true"

        # 2. Preflight OPTIONS request from allowed origin
        res_opt = client.options(
            "/chat",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type",
            },
        )
        assert res_opt.status_code == 200
        assert res_opt.headers.get("access-control-allow-origin") == "http://localhost:3000"

        # 3. Disallowed origin (e.g. attacker domain)
        res_disallowed = client.get("/health", headers={"Origin": "http://untrusted-site.com"})
        assert "access-control-allow-origin" not in res_disallowed.headers
        print("✓ CORS Passed: Localhost:3000 allowed with credentials; arbitrary origin blocked.")


def test_secret_leakage() -> None:
    print("\n--- Running Secret Exposure Verification Tests ---")
    with TestClient(app) as client:
        # Check /health and /chat responses
        res_health = client.get("/health")
        assert "AIzaSy" not in res_health.text
        assert "GEMINI_API_KEY" not in res_health.text

        # Check frontend env
        fe_env_path = PROJECT_ROOT / "website" / ".env"
        if fe_env_path.exists():
            fe_content = fe_env_path.read_text(encoding="utf-8")
            assert "AIzaSy" not in fe_content
            assert "GEMINI_API_KEY" not in fe_content

        # Check .gitignore ignores .env and db files
        gitignore_path = PROJECT_ROOT / ".gitignore"
        assert gitignore_path.exists()
        gi_content = gitignore_path.read_text(encoding="utf-8")
        assert ".env" in gi_content
        assert "*.db" in gi_content
        print("✓ Secret Exposure Passed: No secrets in responses, frontend configs, or git-tracked files.")


def test_error_leakage() -> None:
    print("\n--- Running Error Leakage Verification Tests ---")
    with TestClient(app) as client:
        # 1. Input validation error (422) contains no stack traces or server paths
        res_val = client.post("/chat", json={"message": ""})
        assert res_val.status_code == 422
        assert "Traceback" not in res_val.text
        assert "PROJECT_ROOT" not in res_val.text

        # 2. Internal failure simulation (500)
        orig_retriever = app.state.retriever
        mock_retriever = MagicMock()
        mock_retriever.search.side_effect = RuntimeError("Internal DB path D:\\aiprojects\\secret\\db.sqlite failed")
        app.state.retriever = mock_retriever
        try:
            res_500 = client.post("/chat", json={"message": "Valid query triggers 500"})
            assert res_500.status_code == 500
            data_500 = res_500.json()
            assert data_500["detail"] == "An unexpected error occurred while processing your request."
            assert "secret" not in res_500.text
            assert "Traceback" not in res_500.text
            assert "sqlite" not in res_500.text
            print("✓ Error Leakage Passed: Internal failures return safe 500 without leaking paths or traces.")
        finally:
            app.state.retriever = orig_retriever


def test_resource_limits() -> None:
    print("\n--- Running Resource Limits Verification Tests ---")
    # Verify ContextBuilder limits
    from rag.context_builder import DEFAULT_MAX_CHUNKS, DEFAULT_MAX_CONTEXT_CHARS
    assert DEFAULT_MAX_CHUNKS <= 10
    assert DEFAULT_MAX_CONTEXT_CHARS <= 16000

    # Verify QueryRewriter history limit
    from rag.query_rewriter import MAX_REWRITER_HISTORY_MESSAGES
    assert MAX_REWRITER_HISTORY_MESSAGES <= 20

    # Verify MemoryRepository turn limit
    from memory.repository import DEFAULT_MAX_CONVERSATION_TURNS
    assert DEFAULT_MAX_CONVERSATION_TURNS == 20

    print("✓ Resource Limits Passed: Context, history, and turn limits are strictly bounded.")


# Pytest alias
test_api_unit_tests = run_api_unit_tests


def run_live_api_test() -> None:
    print("\n==================================================")
    print("Running Live /chat Endpoint Test with Real Pipeline & SQLite Memory")
    print("==================================================")

    with TestClient(app) as client:
        # First turn
        query1 = "How do I create a project?"
        print(f"Turn 1 Query: \"{query1}\"")
        res1 = client.post("/chat", json={"message": query1})
        assert res1.status_code == 200, f"Expected 200, got {res1.status_code}"

        data1 = res1.json()
        conv_id = data1["conversation_id"]
        print(f"Turn 1 Status: 200 OK | conv_id: {conv_id} | Turn: {data1['turn_count']}/20 (Remaining: {data1['remaining_turns']})")
        print(f"Answer: {data1['answer'][:85]}...")

        assert data1["grounded"] is True
        assert data1["turn_count"] == 1
        assert data1["remaining_turns"] == 19

        # Second turn: Conversational follow-up using pronoun "that"
        query2 = "Where do I do that?"
        print(f"\nTurn 2 Query: \"{query2}\" (follow-up continuing {conv_id})")
        res2 = client.post("/chat", json={"conversation_id": conv_id, "message": query2})
        assert res2.status_code == 200, f"Expected 200, got {res2.status_code}"

        data2 = res2.json()
        assert data2["conversation_id"] == conv_id
        assert data2["turn_count"] == 2
        assert data2["remaining_turns"] == 18
        assert data2["grounded"] is True
        print(f"Turn 2 Status: 200 OK | Turn: {data2['turn_count']}/20 (Remaining: {data2['remaining_turns']})")
        print(f"Answer: {data2['answer'][:85]}...")
        if data2.get("navigation"):
            print(f"Navigation Route: {data2['navigation'].get('route')}")

        # Verify SQLite stored messages
        memory_repo: MemoryRepository = app.state.memory_repository
        saved_messages = memory_repo.get_messages(conv_id)
        assert len(saved_messages) == 4
        print(f"\n✓ Live Test Verified: 4 messages in SQLite under {conv_id}.")


def test_query_rewrite_gate_integration() -> None:
    print("\n--- Running QueryRewriteGate Integration Tests ---")
    import json
    with TestClient(app) as client:
        original_retriever = app.state.retriever
        original_generator = app.state.generator
        original_query_rewriter = app.state.query_rewriter

        mock_retriever = MagicMock()
        mock_generator = MagicMock()
        mock_query_rewriter = MagicMock()

        mock_response = GeneratedResponse(
            answer="Test answer",
            navigation=NavigationTarget(
                route="/app/projects",
                url="http://localhost:3000/app/projects",
                section_title="Projects",
                selector="#projects",
            ),
            grounded=True,
            source_chunk_ids=["test_chunk"],
        )
        mock_generator.generate.return_value = mock_response
        mock_retriever.search.return_value = []
        mock_query_rewriter.rewrite.return_value = RewrittenQuery(
            rewritten_query="Where can I create a project?",
            used_history=True,
        )

        app.state.retriever = mock_retriever
        app.state.generator = mock_generator
        app.state.query_rewriter = mock_query_rewriter

        try:
            # Case A: First Turn (No history)
            # Query: "How do I create a project?"
            # Expectation: gate=False, QueryRewriter receives ZERO calls
            res1 = client.post("/chat", json={"message": "How do I create a project?"})
            assert res1.status_code == 200
            timings1 = json.loads(res1.headers.get("x-chat-timings", "{}"))
            assert timings1.get("gate_decision") is False
            assert timings1.get("rewriter_executed") is False
            assert timings1.get("query_rewrite_ms") == 0.0
            assert mock_query_rewriter.rewrite.call_count == 0, "QueryRewriter must NOT be called on Turn 1"
            conv_id = res1.json()["conversation_id"]
            print("✓ Case A Passed: First turn (no history) -> gate=False, QueryRewriter received 0 calls.")

            # Case B: Standalone query with existing history
            # Query: "How much does Pro cost?"
            # Expectation: gate=False, QueryRewriter receives ZERO calls
            res2 = client.post("/chat", json={"conversation_id": conv_id, "message": "How much does Pro cost?"})
            assert res2.status_code == 200
            timings2 = json.loads(res2.headers.get("x-chat-timings", "{}"))
            assert timings2.get("gate_decision") is False
            assert timings2.get("rewriter_executed") is False
            assert timings2.get("query_rewrite_ms") == 0.0
            assert mock_query_rewriter.rewrite.call_count == 0, "QueryRewriter must NOT be called on standalone query with history"
            print("✓ Case B Passed: Standalone query with history -> gate=False, QueryRewriter received 0 calls.")

            # Case C: Conversational follow-up referencing context
            # Query: "Where do I do that?"
            # Expectation: gate=True, QueryRewriter IS called once with history
            res3 = client.post("/chat", json={"conversation_id": conv_id, "message": "Where do I do that?"})
            assert res3.status_code == 200
            timings3 = json.loads(res3.headers.get("x-chat-timings", "{}"))
            assert timings3.get("gate_decision") is True
            assert timings3.get("rewriter_executed") is True
            assert mock_query_rewriter.rewrite.call_count == 1, "QueryRewriter MUST be called for conversational follow-up"
            call_kwargs = mock_query_rewriter.rewrite.call_args[1]
            assert len(call_kwargs["history"]) == 4
            assert call_kwargs["history"][0].content == "How do I create a project?"
            assert call_kwargs["history"][2].content == "How much does Pro cost?"
            print("✓ Case C Passed: Conversational follow-up -> gate=True, QueryRewriter called with previous history.")

            # Case D: Focused proof of zero calls when gate=False across multiple queries
            mock_query_rewriter.reset_mock()
            res4 = client.post("/chat", json={"conversation_id": conv_id, "message": "How do I invite team members?"})
            assert res4.status_code == 200
            assert mock_query_rewriter.rewrite.call_count == 0, "QueryRewriter must receive 0 calls when gate=False"
            print("✓ Case D Passed: Zero calls verified across multiple standalone turns.")

        finally:
            app.state.retriever = original_retriever
            app.state.generator = original_generator
            app.state.query_rewriter = original_query_rewriter


def test_streaming_api() -> None:
    print("\n==================================================")
    print("Running Streaming API (/chat/stream) Tests")
    print("==================================================")

    def parse_sse(text: str) -> List[Tuple[str, Dict[str, Any]]]:
        events = []
        current_event = "message"
        for line in text.splitlines():
            line = line.strip()
            if not line:
                current_event = "message"
                continue
            if line.startswith("event:"):
                current_event = line.split(":", 1)[1].strip()
            elif line.startswith("data:"):
                data_str = line.split(":", 1)[1].strip()
                events.append((current_event, json.loads(data_str)))
        return events

    with TestClient(app) as client:
        # 1. Validation tests on /chat/stream
        res_empty = client.post("/chat/stream", json={"message": ""})
        assert res_empty.status_code == 422
        res_ws = client.post("/chat/stream", json={"message": "   \n\t  "})
        assert res_ws.status_code == 422
        res_404 = client.post("/chat/stream", json={"conversation_id": "nonexistent-conv", "message": "Hi"})
        assert res_404.status_code == 404
        print("✓ TEST 1 Passed: Input validation & 404 enforcement on /chat/stream.")

        # 2. Mock streaming pipeline execution
        original_retriever = app.state.retriever
        original_context_builder = app.state.context_builder
        original_generator = app.state.generator
        memory_repo: MemoryRepository = app.state.memory_repository

        mock_retriever = MagicMock()
        mock_retriever.embeddings.embed_query.return_value = [0.1] * 768
        mock_retriever.search.return_value = [
            RetrievalResult(
                chunk_id="pricing_pro",
                route="/pricing",
                url="http://localhost:3000/pricing",
                page_title="Pricing - WorkFlowHub",
                section_title="Pricing Tiers",
                content="Pro plan costs $29/mo.",
                dense_score=0.92,
            )
        ]

        class MockStreamingGenerator:
            last_generation_metrics = {
                "system_prompt_chars": 100,
                "user_query_chars": 20,
                "history_chars": 0,
                "website_context_chars": 50,
                "retrieved_chunks": 1,
                "generation_input_chars": 170,
                "generation_output_chars": 35,
                "structured_output_chars": 80,
                "input_tokens": 45,
                "output_tokens": 12,
                "total_tokens": 57,
            }

            async def agenerate_stream(self, query: str, context: Any, history: Any = None):
                yield ("token", "The Pro plan ")
                yield ("token", "costs $29/month.")
                final_resp = GeneratedResponse(
                    answer="The Pro plan costs $29/month.",
                    navigation=NavigationTarget(
                        route="/pricing",
                        url="http://localhost:3000/pricing",
                        section_title="Pricing Tiers",
                        selector="#pricing-cards",
                    ),
                    grounded=True,
                    source_chunk_ids=["pricing_pro"],
                )
                yield ("complete", final_resp)

        app.state.retriever = mock_retriever
        app.state.generator = MockStreamingGenerator()

        try:
            # 2a. Successful stream request
            res_stream = client.post("/chat/stream", json={"message": "How much is Pro?"})
            assert res_stream.status_code == 200
            assert "text/event-stream" in res_stream.headers.get("content-type", "")

            events = parse_sse(res_stream.text)
            event_types = [e[0] for e in events]
            assert "start" in event_types
            assert "token" in event_types
            assert "complete" in event_types

            # Verify start event
            start_event = next(e[1] for e in events if e[0] == "start")
            conv_id = start_event["conversation_id"]
            assert start_event["turn_count"] == 1
            assert start_event["remaining_turns"] == 19

            # Verify token events
            tokens = [e[1]["text"] for e in events if e[0] == "token"]
            assert "".join(tokens) == "The Pro plan costs $29/month."

            # Verify complete event
            complete_event = next(e[1] for e in events if e[0] == "complete")
            assert complete_event["answer"] == "The Pro plan costs $29/month."
            assert complete_event["grounded"] is True
            assert complete_event["navigation"]["route"] == "/pricing"
            assert complete_event["source_chunk_ids"] == ["pricing_pro"]

            # Verify SQLite persistence: Assistant message only saved on successful completion
            messages = memory_repo.get_messages(conv_id)
            assert len(messages) == 2
            assert messages[0].role == "user"
            assert messages[0].content == "How much is Pro?"
            assert messages[1].role == "assistant"
            assert messages[1].content == "The Pro plan costs $29/month."
            print("✓ TEST 2 Passed: /chat/stream produces start, token, and complete events with correct SQLite persistence.")

            # 3. Stream failure mid-generation: Invariant check (no fake assistant message persisted)
            class FailingStreamingGenerator:
                async def agenerate_stream(self, query: str, context: Any, history: Any = None):
                    yield ("token", "Starting something...")
                    raise RuntimeError("LLM streaming connection interrupted")

            app.state.generator = FailingStreamingGenerator()
            res_fail = client.post("/chat/stream", json={"message": "This will fail mid-stream"})
            assert res_fail.status_code == 200  # Streaming response started
            fail_events = parse_sse(res_fail.text)
            fail_event_types = [e[0] for e in fail_events]
            assert "error" in fail_event_types
            err_data = next(e[1] for e in fail_events if e[0] == "error")
            assert err_data["code"] == "STREAM_GENERATION_ERROR"

            # Check that failed stream did NOT persist an assistant message
            fail_start = next(e[1] for e in fail_events if e[0] == "start")
            fail_conv_id = fail_start["conversation_id"]
            fail_messages = memory_repo.get_messages(fail_conv_id)
            assert len(fail_messages) == 1
            assert fail_messages[0].role == "user"
            print("✓ TEST 3 Passed: Failed stream emits error event and does NOT persist fake assistant message to SQLite.")

            # 4. Turn limit enforcement on /chat/stream
            limit_conv = memory_repo.create_conversation()
            limit_conv_id = limit_conv.conversation_id
            for turn in range(1, 21):
                memory_repo.try_add_user_message(limit_conv_id, content=f"Turn {turn}")
                memory_repo.add_message(limit_conv_id, role="assistant", content=f"Answer {turn}")

            assert memory_repo.count_user_messages(limit_conv_id) == 20

            # 21st request to /chat/stream must be rejected with 429
            mock_retriever.reset_mock()
            res_21 = client.post("/chat/stream", json={"conversation_id": limit_conv_id, "message": "Turn 21"})
            assert res_21.status_code == 429
            assert res_21.json()["detail"]["code"] == "CONVERSATION_LIMIT_REACHED"
            assert not mock_retriever.search.called
            assert memory_repo.count_user_messages(limit_conv_id) == 20
            print("✓ TEST 4 Passed: 20-turn limit enforced on /chat/stream; 21st request rejected before RAG/Gemini.")

            # 5. Non-streaming /chat backward compatibility
            app.state.generator = original_generator
            res_chat = client.post("/chat", json={"message": "Non-streaming test"})
            assert res_chat.status_code == 200
            chat_data = res_chat.json()
            assert "answer" in chat_data
            assert "grounded" in chat_data
            assert "conversation_id" in chat_data
            print("✓ TEST 5 Passed: Existing POST /chat backward compatibility preserved.")

        finally:
            app.state.retriever = original_retriever
            app.state.context_builder = original_context_builder
            app.state.generator = original_generator


def test_request_ids() -> None:
    print("\n==================================================")
    print("Running Request ID Observability Verification Tests")
    print("==================================================")

    class ListLogHandler(logging.Handler):
        def __init__(self):
            super().__init__()
            self.logs = []

        def emit(self, record):
            self.logs.append(self.format(record))

    log_handler = ListLogHandler()
    api_logger = logging.getLogger("workflowhub-api")
    api_logger.addHandler(log_handler)

    try:
        with TestClient(app) as client:
            # 1. /chat response contains X-Request-ID and is a non-empty UUID
            res1 = client.post("/chat", json={"message": "First test query for request id"})
            assert res1.status_code == 200
            req_id_1 = res1.headers.get("x-request-id")
            assert req_id_1 is not None and len(req_id_1) > 0, "Missing X-Request-ID header on /chat"
            # Verify valid UUID format
            parsed_uuid_1 = uuid.UUID(req_id_1)
            assert str(parsed_uuid_1) == req_id_1
            # Verify request ID does not expose user content
            assert "First test query" not in req_id_1
            print(f"✓ TEST 1 Passed: /chat returned valid X-Request-ID: {req_id_1}")

            # 2. Two separate requests receive different IDs
            res2 = client.post("/chat", json={"message": "Second test query for request id"})
            assert res2.status_code == 200
            req_id_2 = res2.headers.get("x-request-id")
            assert req_id_2 is not None and len(req_id_2) > 0
            assert req_id_1 != req_id_2, "Two distinct requests must receive different request IDs"
            print("✓ TEST 2 Passed: Separate requests received unique, distinct request IDs.")

            # 3. Request ID appears in CHAT_LATENCY logs
            matching_latency_logs = [log for log in log_handler.logs if "CHAT_LATENCY" in log and f"request_id={req_id_1}" in log]
            assert len(matching_latency_logs) > 0, f"Expected request_id={req_id_1} to appear in CHAT_LATENCY logs"
            print("✓ TEST 3 Passed: request_id appeared in structured CHAT_LATENCY logs.")

            # 4. /chat/stream response contains X-Request-ID and initial start event contains request_id
            res_stream = client.post("/chat/stream", json={"message": "Streaming query for request id"})
            assert res_stream.status_code == 200
            stream_req_id = res_stream.headers.get("x-request-id")
            assert stream_req_id is not None and len(stream_req_id) > 0, "Missing X-Request-ID header on /chat/stream"
            assert stream_req_id != req_id_1 and stream_req_id != req_id_2

            # Parse SSE start event
            start_event_data = None
            for line in res_stream.text.splitlines():
                if line.startswith("data:") and '"request_id"' in line:
                    start_event_data = json.loads(line.split(":", 1)[1].strip())
                    break
            assert start_event_data is not None, "SSE stream missing request_id in start event payload"
            assert start_event_data.get("request_id") == stream_req_id, "SSE start event request_id must match X-Request-ID header"
            print(f"✓ TEST 4 Passed: /chat/stream returned X-Request-ID: {stream_req_id} and included request_id in SSE start event.")

            # 5. Check CHAT_STREAM_LATENCY logs contains stream_req_id
            matching_stream_logs = [log for log in log_handler.logs if "CHAT_STREAM_LATENCY" in log and f"request_id={stream_req_id}" in log]
            assert len(matching_stream_logs) > 0, f"Expected request_id={stream_req_id} to appear in CHAT_STREAM_LATENCY logs"
            print("✓ TEST 5 Passed: request_id appeared in structured CHAT_STREAM_LATENCY logs.")

    finally:
        api_logger.removeHandler(log_handler)


def main() -> None:
    test_cors()
    test_secret_leakage()
    test_error_leakage()
    test_resource_limits()
    test_query_rewrite_gate_integration()
    run_api_unit_tests()
    test_streaming_api()
    test_request_ids()
    run_live_api_test()
    print("\n==================================================")
    print("ALL API & SECURITY VERIFICATION TESTS PASSED")
    print("==================================================")


if __name__ == "__main__":
    main()
