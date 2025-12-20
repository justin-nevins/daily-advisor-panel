# src/services/mock_memory.py
"""
Memory service adapter for Daily Advisor Panel.

Supports both mock (in-memory) and real (SQLite) implementations.
Set USE_REAL_MEMORY=true in environment to use ai-memory-system.
"""

import os
from typing import List, Optional
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

# Toggle: set USE_REAL_MEMORY=true to use ai-memory-system
USE_REAL_MEMORY = os.getenv("USE_REAL_MEMORY", "false").lower() == "true"


class MemoryType(Enum):
    SHORT_TERM = "short_term"
    EPISODIC = "episodic"
    SEMANTIC = "semantic"
    PROCEDURAL = "procedural"


@dataclass
class Memory:
    id: str
    content: str
    type: MemoryType
    importance: float
    created_at: datetime
    user_id: str
    metadata: Optional[dict] = None


class MockMemoryService:
    """In-memory mock implementation for development."""

    def __init__(self):
        self._memories = {}  # user_id -> list of memories

    async def remember(self, user_id: str, content: str,
                       type: MemoryType, importance: float = 0.5,
                       metadata: dict = None) -> str:
        import uuid
        memory_id = str(uuid.uuid4())
        if user_id not in self._memories:
            self._memories[user_id] = []
        self._memories[user_id].append(Memory(
            id=memory_id,
            content=content,
            type=type,
            importance=importance,
            created_at=datetime.now(),
            user_id=user_id,
            metadata=metadata
        ))
        return memory_id

    async def recall(self, user_id: str, query: str,
                     types: List[MemoryType] = None,
                     limit: int = 10) -> List[Memory]:
        if user_id not in self._memories:
            return []
        memories = self._memories[user_id]
        # Simple keyword matching
        query_lower = query.lower()
        matches = [m for m in memories if query_lower in m.content.lower()]
        return matches[:limit]

    async def forget(self, user_id: str, memory_id: str) -> bool:
        if user_id not in self._memories:
            return False
        self._memories[user_id] = [
            m for m in self._memories[user_id] if m.id != memory_id
        ]
        return True

    async def get_context(self, user_id: str, limit: int = 20) -> str:
        if user_id not in self._memories:
            return ""
        memories = self._memories[user_id][-limit:]
        return "\n".join([f"- {m.content}" for m in memories])


def _create_memory_service():
    """Factory function to create the appropriate memory service."""
    if USE_REAL_MEMORY:
        try:
            from ai_memory import SQLiteMemoryService
            db_path = os.getenv("MEMORY_DB_PATH", "~/.dap/memories.db")
            db_path = os.path.expanduser(db_path)
            os.makedirs(os.path.dirname(db_path), exist_ok=True)
            print(f"[Memory] Using real SQLiteMemoryService at {db_path}")
            return SQLiteMemoryService(db_path=db_path)
        except ImportError:
            print("[Memory] ai-memory-system not installed, falling back to mock")
            return MockMemoryService()
    else:
        print("[Memory] Using MockMemoryService (set USE_REAL_MEMORY=true for real)")
        return MockMemoryService()


# Singleton for use across the app
memory_service = _create_memory_service()
