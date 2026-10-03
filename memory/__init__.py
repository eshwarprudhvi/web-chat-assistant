"""
memory/
=======
Persistent conversation storage layer for the WorkFlowHub AI Assistant.
Manages conversations and messages using SQLite with turn limit enforcement.
"""

from memory.models import Conversation, Message
from memory.database import DatabaseManager
from memory.repository import (
    MemoryRepository,
    ConversationNotFoundError,
    ConversationLimitExceededError,
    MAX_CONVERSATION_TURNS,
    DEFAULT_MAX_CONVERSATION_TURNS,
)

__all__ = [
    "Conversation",
    "Message",
    "DatabaseManager",
    "MemoryRepository",
    "ConversationNotFoundError",
    "ConversationLimitExceededError",
    "MAX_CONVERSATION_TURNS",
    "DEFAULT_MAX_CONVERSATION_TURNS",
]
