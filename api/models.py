"""
api/models.py
=============
API Request and Response schemas for the WorkFlowHub AI Assistant.
Reuses existing GeneratedResponse and NavigationTarget schemas from rag.models
and integrates conversation_id, turn_count, and remaining_turns for persistent SQLite session tracking.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, StrictStr, field_validator

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Reuse existing GeneratedResponse & NavigationTarget from rag.models (No duplication)
from rag.models import GeneratedResponse, NavigationTarget

CONVERSATION_ID_REGEX = re.compile(r"^[a-zA-Z0-9_\-]{1,64}$")
MAX_MESSAGE_LENGTH = 1000


class ChatRequest(BaseModel):
    """
    Incoming chat question request model with hardened input validation.
    - message: required string (1-1000 characters, non-whitespace, non-coerced StrictStr).
    - conversation_id: optional safe identifier (1-64 chars, alphanumeric, underscores, hyphens only).
    - Unknown/unexpected extra fields are strictly forbidden.
    """
    model_config = ConfigDict(extra="forbid")

    conversation_id: Optional[StrictStr] = Field(
        default=None,
        min_length=1,
        max_length=64,
        description="Optional unique identifier to continue an existing conversation (1-64 alphanumeric, underscore, hyphen chars)",
        examples=["conv_1234567890ab"],
    )
    message: StrictStr = Field(
        ...,
        min_length=1,
        max_length=MAX_MESSAGE_LENGTH,
        description="User question or query about WorkFlowHub (max 1000 characters)",
        examples=["How do I create a project?"],
    )

    @field_validator("message")
    @classmethod
    def validate_non_whitespace(cls, value: str) -> str:
        trimmed = value.strip()
        if not trimmed:
            raise ValueError("Message cannot be empty or contain only whitespace.")
        return trimmed

    @field_validator("conversation_id")
    @classmethod
    def validate_conversation_id(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        trimmed = value.strip()
        if not trimmed:
            raise ValueError("conversation_id cannot be empty or contain only whitespace.")
        if not CONVERSATION_ID_REGEX.match(trimmed):
            raise ValueError(
                "Invalid conversation_id format. Must be 1-64 characters containing only alphanumeric characters, underscores, and hyphens."
            )
        return trimmed


class ChatResponse(GeneratedResponse):
    """
    Outgoing chat response model.
    Exposes all GeneratedResponse fields (answer, grounded, navigation, source_chunk_ids)
    along with persistent conversation session and turn tracking metadata.
    """
    conversation_id: str = Field(
        description="Persistent conversation session identifier",
        examples=["conv_1234567890ab"],
    )
    turn_count: int = Field(
        description="Total number of user requests made in this conversation session",
        examples=[1],
    )
    remaining_turns: int = Field(
        description="Remaining number of user requests allowed before reaching the maximum limit",
        examples=[19],
    )


class HealthResponse(BaseModel):
    """Health check response schema."""
    status: str = Field(default="ok", description="Server health status")
