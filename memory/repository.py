"""
memory/repository.py
====================
Repository interface for creating conversations and persisting / querying messages in SQLite.
Enforces a hard limit of maximum user requests (turns) per conversation.
"""

from __future__ import annotations

import os
import uuid
from typing import List, Optional, Tuple
from memory.database import DatabaseManager
from memory.models import Conversation, Message, RoleType, utc_now_iso

DEFAULT_MAX_CONVERSATION_TURNS = 20
MAX_CONVERSATION_TURNS = int(os.getenv("MAX_CONVERSATION_TURNS", str(DEFAULT_MAX_CONVERSATION_TURNS)))


class ConversationNotFoundError(Exception):
    """Raised when a requested conversation session does not exist."""
    pass


class ConversationLimitExceededError(Exception):
    """Raised when a conversation exceeds the maximum allowed user requests."""

    def __init__(self, conversation_id: str, current_count: int, max_turns: int) -> None:
        self.conversation_id = conversation_id
        self.current_count = current_count
        self.max_turns = max_turns
        super().__init__(
            f"Conversation '{conversation_id}' has reached the maximum of {max_turns} user requests."
        )


class MemoryRepository:
    """
    Data access layer for conversation history and message persistence.
    Operates strictly on SQLite without dependencies on RAG, LLMs, or web frameworks.
    """

    def __init__(self, db_manager: Optional[DatabaseManager] = None) -> None:
        self.db = db_manager or DatabaseManager()

    def create_conversation(self, conversation_id: Optional[str] = None) -> Conversation:
        """
        Creates and stores a new conversation session.
        Generates a unique UUID4 identifier if none is provided.
        """
        conv_id = conversation_id or f"conv_{uuid.uuid4().hex[:12]}"
        now = utc_now_iso()

        with self.db.get_connection() as conn:
            conn.execute(
                """
                INSERT INTO conversations (conversation_id, created_at, updated_at)
                VALUES (?, ?, ?);
                """,
                (conv_id, now, now),
            )

        return Conversation(conversation_id=conv_id, created_at=now, updated_at=now)

    def get_conversation(self, conversation_id: str) -> Optional[Conversation]:
        """
        Retrieves a conversation by its unique identifier.
        Returns None if no matching conversation exists.
        """
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT conversation_id, created_at, updated_at
                FROM conversations
                WHERE conversation_id = ?;
                """,
                (conversation_id,),
            )
            row = cursor.fetchone()

        if row is None:
            return None

        return Conversation(
            conversation_id=row["conversation_id"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def count_user_messages(self, conversation_id: str) -> int:
        """
        Counts the total number of USER requests in a conversation.
        Only counts messages with role = 'user'. Does not count assistant messages.
        """
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT COUNT(*) as count
                FROM messages
                WHERE conversation_id = ? AND role = 'user';
                """,
                (conversation_id,),
            )
            row = cursor.fetchone()
            return int(row["count"]) if row else 0

    def get_conversation_turns(
        self, conversation_id: str, max_turns: int = DEFAULT_MAX_CONVERSATION_TURNS
    ) -> Tuple[int, int]:
        """
        Returns (current_user_turns, remaining_turns) for a conversation.
        """
        user_count = self.count_user_messages(conversation_id)
        remaining = max(0, max_turns - user_count)
        return user_count, remaining

    def try_add_user_message(
        self,
        conversation_id: str,
        content: str,
        max_turns: int = DEFAULT_MAX_CONVERSATION_TURNS,
        message_id: Optional[str] = None,
    ) -> Tuple[Message, int, int]:
        """
        Atomically checks the turn limit and adds a user message if within limit.
        Guarantees that user request count <= max_turns and avoids race conditions.

        Returns:
            Tuple of (Message, new_turn_count, remaining_turns)

        Raises:
            ConversationNotFoundError: If conversation does not exist.
            ConversationLimitExceededError: If conversation already has max_turns user requests.
        """
        msg_id = message_id or f"msg_{uuid.uuid4().hex[:12]}"
        now = utc_now_iso()

        with self.db.get_connection() as conn:
            # 1. Verify conversation exists
            cursor = conn.execute(
                """
                SELECT conversation_id FROM conversations WHERE conversation_id = ?;
                """,
                (conversation_id,),
            )
            if cursor.fetchone() is None:
                raise ConversationNotFoundError(f"Conversation '{conversation_id}' not found.")

            # 2. Count current user messages inside the atomic transaction
            cursor = conn.execute(
                """
                SELECT COUNT(*) as count
                FROM messages
                WHERE conversation_id = ? AND role = 'user';
                """,
                (conversation_id,),
            )
            current_count = int(cursor.fetchone()["count"])

            # 3. Reject if already at the turn limit
            if current_count >= max_turns:
                raise ConversationLimitExceededError(
                    conversation_id=conversation_id,
                    current_count=current_count,
                    max_turns=max_turns,
                )

            # 4. Insert user message
            conn.execute(
                """
                INSERT INTO messages (id, conversation_id, role, content, created_at)
                VALUES (?, ?, 'user', ?, ?);
                """,
                (msg_id, conversation_id, content, now),
            )

            # 5. Update conversation timestamp
            conn.execute(
                """
                UPDATE conversations
                SET updated_at = ?
                WHERE conversation_id = ?;
                """,
                (now, conversation_id),
            )

            new_turn_count = current_count + 1
            remaining_turns = max(0, max_turns - new_turn_count)

        message = Message(
            id=msg_id,
            conversation_id=conversation_id,
            role="user",
            content=content,
            created_at=now,
        )
        return message, new_turn_count, remaining_turns

    def add_message(
        self,
        conversation_id: str,
        role: RoleType,
        content: str,
        message_id: Optional[str] = None,
    ) -> Message:
        """
        Appends a conversational message (e.g. assistant response) to the specified
        conversation and updates the conversation's last modified timestamp.
        """
        msg_id = message_id or f"msg_{uuid.uuid4().hex[:12]}"
        now = utc_now_iso()

        with self.db.get_connection() as conn:
            # 1. Insert message
            conn.execute(
                """
                INSERT INTO messages (id, conversation_id, role, content, created_at)
                VALUES (?, ?, ?, ?, ?);
                """,
                (msg_id, conversation_id, role, content, now),
            )
            # 2. Update conversation updated_at
            conn.execute(
                """
                UPDATE conversations
                SET updated_at = ?
                WHERE conversation_id = ?;
                """,
                (now, conversation_id),
            )

        return Message(
            id=msg_id,
            conversation_id=conversation_id,
            role=role,
            content=content,
            created_at=now,
        )

    def get_messages(self, conversation_id: str, limit: int = 20) -> List[Message]:
        """
        Retrieves the most recent messages for a conversation up to limit,
        returned in chronological order (oldest to newest).
        """
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT id, conversation_id, role, content, created_at
                FROM (
                    SELECT id, conversation_id, role, content, created_at, rowid
                    FROM messages
                    WHERE conversation_id = ?
                    ORDER BY created_at DESC, rowid DESC
                    LIMIT ?
                )
                ORDER BY created_at ASC, rowid ASC;
                """,
                (conversation_id, limit),
            )
            rows = cursor.fetchall()

        return [
            Message(
                id=row["id"],
                conversation_id=row["conversation_id"],
                role=row["role"],
                content=row["content"],
                created_at=row["created_at"],
            )
            for row in rows
        ]

    def update_conversation_timestamp(self, conversation_id: str) -> None:
        """Updates the updated_at timestamp of a conversation to current UTC time."""
        now = utc_now_iso()
        with self.db.get_connection() as conn:
            conn.execute(
                """
                UPDATE conversations
                SET updated_at = ?
                WHERE conversation_id = ?;
                """,
                (now, conversation_id),
            )

    def close(self) -> None:
        """Closes the underlying database manager connection."""
        self.db.close()
