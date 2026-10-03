"""
memory/models.py
================
Domain models for persistent conversation and message storage.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, Field

RoleType = Literal["user", "assistant"]


def utc_now_iso() -> str:
    """Returns current UTC timestamp in ISO 8601 format."""
    return datetime.now(timezone.utc).isoformat()


class Message(BaseModel):
    """
    Individual conversational message domain model.
    """
    id: str = Field(description="Unique message identifier (UUID)")
    conversation_id: str = Field(description="Associated conversation identifier")
    role: RoleType = Field(description="Role of message sender: 'user' or 'assistant'")
    content: str = Field(description="Actual conversational message text content")
    created_at: str = Field(
        default_factory=utc_now_iso,
        description="ISO 8601 UTC timestamp when message was created",
    )


class Conversation(BaseModel):
    """
    Conversation session domain model.
    """
    conversation_id: str = Field(description="Unique conversation identifier (UUID)")
    created_at: str = Field(
        default_factory=utc_now_iso,
        description="ISO 8601 UTC timestamp when conversation was created",
    )
    updated_at: str = Field(
        default_factory=utc_now_iso,
        description="ISO 8601 UTC timestamp when conversation was last updated",
    )
