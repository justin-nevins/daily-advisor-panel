# src/services/mock_memory.py

from typing import List, Optional
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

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
    """Mock implementation - replace with real ai-memory-system later"""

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
        return "
".join([f"- {m.content}" for m in memories])

# Singleton for use across the app
memory_service = MockMemoryService()
