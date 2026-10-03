"""
memory/test_memory.py
=====================
Unit test suite for SQLite conversation and message memory persistence
including the 20-user-request conversation turn limit.

Tests:
1. TEST 1: Create conversation and store initial messages.
2. TEST 2: Continue existing conversation and verify message accumulation.
3. TEST 3: Persistence test across process / repository re-initialization.
4. TEST 4: Non-existent / invalid conversation handling.
5. TEST 5: Message order verification (exact chronological order).
6. TEST 6: History limit verification (returns latest N in chronological order while preserving all in DB).
7. TEST 7: User request count verification (counts role='user' only).
8. TEST 8: Hard turn limit: Requests 1..20 succeed, Request 21 is rejected.
9. TEST 9: Rejected 21st request does NOT insert any message in SQLite.
10. TEST 10: New conversation starts with 0 user messages and fresh 20-request allowance.
11. TEST 11: Turn count persistence across database re-initialization.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

# Ensure UTF-8 output on Windows consoles
if sys.platform == "win32":
    if hasattr(sys.stdout, "reconfigure"):
        getattr(sys.stdout, "reconfigure")(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        getattr(sys.stderr, "reconfigure")(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from memory.database import DatabaseManager
from memory.repository import (
    MemoryRepository,
    ConversationLimitExceededError,
    ConversationNotFoundError,
)


def test_memory_lifecycle() -> None:
    print("==================================================")
    print("Running SQLite Memory Repository Unit Tests")
    print("==================================================")

    # Use a temporary database file for test isolation
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tf:
        temp_db_path = tf.name

    try:
        db = DatabaseManager(temp_db_path)
        repo = MemoryRepository(db)

        # ----------------------------------------------------
        # TEST 1: Create conversation
        # ----------------------------------------------------
        conv = repo.create_conversation()
        assert conv.conversation_id is not None
        assert conv.conversation_id.startswith("conv_")
        print(f"✓ TEST 1 Passed: Created conversation with ID: {conv.conversation_id}")

        msg_u1, turns, rem = repo.try_add_user_message(conv.conversation_id, content="How do I create a project?")
        assert msg_u1.role == "user"
        assert turns == 1
        assert rem == 19
        msg_a1 = repo.add_message(conv.conversation_id, role="assistant", content="You can create projects under /app/projects.")
        assert msg_a1.role == "assistant"
        print("✓ TEST 1 Passed: User and assistant messages stored successfully.")

        # ----------------------------------------------------
        # TEST 2: Continue conversation
        # ----------------------------------------------------
        msg_u2, turns2, rem2 = repo.try_add_user_message(conv.conversation_id, content="Where can I see all my projects?")
        assert turns2 == 2
        assert rem2 == 18
        msg_a2 = repo.add_message(conv.conversation_id, role="assistant", content="Go to the Projects catalog at /app/projects.")

        messages = repo.get_messages(conv.conversation_id)
        assert len(messages) == 4, f"Expected 4 messages, got {len(messages)}"
        assert messages[0].content == "How do I create a project?"
        assert messages[1].content == "You can create projects under /app/projects."
        assert messages[2].content == "Where can I see all my projects?"
        assert messages[3].content == "Go to the Projects catalog at /app/projects."
        print("✓ TEST 2 Passed: Conversation continued with 4 messages accumulated.")

        # ----------------------------------------------------
        # TEST 3: Persistence across re-initialization
        # ----------------------------------------------------
        repo.close()
        db.close()

        # Reopen with fresh DatabaseManager and MemoryRepository instances
        db_reopened = DatabaseManager(temp_db_path)
        repo_reopened = MemoryRepository(db_reopened)

        loaded_conv = repo_reopened.get_conversation(conv.conversation_id)
        assert loaded_conv is not None, "Failed to load conversation after reopening database"
        assert loaded_conv.conversation_id == conv.conversation_id

        loaded_messages = repo_reopened.get_messages(conv.conversation_id)
        assert len(loaded_messages) == 4, f"Expected 4 messages after reload, got {len(loaded_messages)}"
        assert loaded_messages[0].content == "How do I create a project?"
        print("✓ TEST 3 Passed: Persistence verified across database re-initialization.")

        # ----------------------------------------------------
        # TEST 4: Invalid / non-existent conversation
        # ----------------------------------------------------
        non_existent = repo_reopened.get_conversation("does-not-exist")
        assert non_existent is None, "Non-existent conversation should return None"

        empty_messages = repo_reopened.get_messages("does-not-exist")
        assert empty_messages == [], "Non-existent conversation messages should return empty list"

        try:
            repo_reopened.try_add_user_message("does-not-exist", content="Hello")
            assert False, "Should have raised ConversationNotFoundError"
        except ConversationNotFoundError:
            pass
        print("✓ TEST 4 Passed: Non-existent conversation handled cleanly.")

        # ----------------------------------------------------
        # TEST 5: Message ordering
        # ----------------------------------------------------
        conv2 = repo_reopened.create_conversation("test_order_conv")
        repo_reopened.try_add_user_message("test_order_conv", content="User 1")
        repo_reopened.add_message("test_order_conv", role="assistant", content="Assistant 1")
        repo_reopened.try_add_user_message("test_order_conv", content="User 2")
        repo_reopened.add_message("test_order_conv", role="assistant", content="Assistant 2")

        ordered_msgs = repo_reopened.get_messages("test_order_conv")
        assert [m.content for m in ordered_msgs] == ["User 1", "Assistant 1", "User 2", "Assistant 2"]
        print("✓ TEST 5 Passed: Strict chronological message ordering verified.")

        # ----------------------------------------------------
        # TEST 6: History limit
        # ----------------------------------------------------
        conv3 = repo_reopened.create_conversation("test_limit_conv")
        for i in range(1, 11):  # 10 user messages
            repo_reopened.try_add_user_message("test_limit_conv", content=f"Message {i}")

        # Limit to 5
        limited_msgs = repo_reopened.get_messages("test_limit_conv", limit=5)
        assert len(limited_msgs) == 5, f"Expected 5 messages, got {len(limited_msgs)}"
        assert [m.content for m in limited_msgs] == ["Message 6", "Message 7", "Message 8", "Message 9", "Message 10"]
        print("✓ TEST 6 Passed: History limit returns the latest N messages in chronological order.")

        # ----------------------------------------------------
        # TEST 7: User request count (role='user' only)
        # ----------------------------------------------------
        conv_turns = repo_reopened.create_conversation("test_turn_count_conv")
        assert repo_reopened.count_user_messages("test_turn_count_conv") == 0
        repo_reopened.try_add_user_message("test_turn_count_conv", content="U1")
        repo_reopened.add_message("test_turn_count_conv", role="assistant", content="A1")
        repo_reopened.try_add_user_message("test_turn_count_conv", content="U2")
        repo_reopened.add_message("test_turn_count_conv", role="assistant", content="A2")
        # 2 user messages, 2 assistant messages -> count_user_messages must be 2
        assert repo_reopened.count_user_messages("test_turn_count_conv") == 2
        turns, rem = repo_reopened.get_conversation_turns("test_turn_count_conv", max_turns=20)
        assert turns == 2
        assert rem == 18
        print("✓ TEST 7 Passed: count_user_messages strictly counts role='user' only.")

        # ----------------------------------------------------
        # TEST 8 & 9: 20 user requests allowed, 21st rejected without DB write
        # ----------------------------------------------------
        conv_20 = repo_reopened.create_conversation("test_20_limit_conv")
        # Add 20 user requests + 20 assistant responses
        for turn_idx in range(1, 21):
            msg, t_count, r_count = repo_reopened.try_add_user_message(
                "test_20_limit_conv",
                content=f"User request {turn_idx}",
                max_turns=20,
            )
            assert t_count == turn_idx
            assert r_count == 20 - turn_idx
            repo_reopened.add_message("test_20_limit_conv", role="assistant", content=f"Assistant response {turn_idx}")

        # Check total messages = 40 (20 user + 20 assistant)
        assert repo_reopened.count_user_messages("test_20_limit_conv") == 20
        all_msgs = repo_reopened.get_messages("test_20_limit_conv", limit=100)
        assert len(all_msgs) == 40
        print("✓ TEST 8 Passed: Requests 1 through 20 successfully stored (total 40 messages).")

        # 21st request MUST be rejected
        rejected = False
        try:
            repo_reopened.try_add_user_message(
                "test_20_limit_conv",
                content="User request 21",
                max_turns=20,
            )
        except ConversationLimitExceededError as err:
            rejected = True
            assert err.current_count == 20
            assert err.max_turns == 20

        assert rejected, "21st request was NOT rejected!"
        # Verify no message was added to SQLite for the 21st request
        assert repo_reopened.count_user_messages("test_20_limit_conv") == 20
        assert len(repo_reopened.get_messages("test_20_limit_conv", limit=100)) == 40
        print("✓ TEST 9 Passed: 21st request rejected without modifying SQLite.")

        # ----------------------------------------------------
        # TEST 10: New conversation starts at 0
        # ----------------------------------------------------
        conv_fresh = repo_reopened.create_conversation("test_fresh_conv")
        assert repo_reopened.count_user_messages("test_fresh_conv") == 0
        fresh_msg, f_turns, f_rem = repo_reopened.try_add_user_message("test_fresh_conv", content="Hello fresh")
        assert f_turns == 1
        assert f_rem == 19
        print("✓ TEST 10 Passed: New conversation starts with 0 user messages and fresh 20-request limit.")

        # ----------------------------------------------------
        # TEST 11: Turn count persistence across DB re-initialization
        # ----------------------------------------------------
        repo_reopened.close()
        db_reopened.close()

        db_reopened2 = DatabaseManager(temp_db_path)
        repo_reopened2 = MemoryRepository(db_reopened2)

        persisted_user_count = repo_reopened2.count_user_messages("test_20_limit_conv")
        assert persisted_user_count == 20, f"Expected 20 persisted user messages, got {persisted_user_count}"

        # 21st request still rejected after reload
        still_rejected = False
        try:
            repo_reopened2.try_add_user_message("test_20_limit_conv", content="User request 21 after restart", max_turns=20)
        except ConversationLimitExceededError:
            still_rejected = True
        assert still_rejected, "21st request after reload was NOT rejected!"
        print("✓ TEST 11 Passed: Turn count and limit enforcement persisted across DB reload.")

        repo_reopened2.close()
        db_reopened2.close()

    finally:
        # Clean up temporary database file
        try:
            Path(temp_db_path).unlink(missing_ok=True)
            Path(f"{temp_db_path}-wal").unlink(missing_ok=True)
            Path(f"{temp_db_path}-shm").unlink(missing_ok=True)
        except Exception:
            pass

    print("\n==================================================")
    print("ALL MEMORY UNIT TESTS PASSED (11/11)")
    print("==================================================")


if __name__ == "__main__":
    test_memory_lifecycle()
