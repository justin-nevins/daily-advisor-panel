from __future__ import annotations
"""
Configuration module for Daily Advisor Panel.
Loads API keys and settings from environment variables.
"""

import os
import uuid
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from typing import Optional

# Load .env file
load_dotenv()


class UserContext(BaseModel):
    """
    User identity context for session-aware operations.
    Required for Zep memory isolation and future OAuth integrations.
    """
    user_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    # Future: connected_services: list[str] = []  # e.g., ["gmail", "calendar"]

    @classmethod
    def anonymous(cls) -> "UserContext":
        """Create an anonymous user context (for backwards compatibility)."""
        return cls()


# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
ADVISORS_DIR = PROJECT_ROOT / "advisors"
COUNCIL_DIR = ADVISORS_DIR / "council"
DOMAIN_EXPERTS_DIR = ADVISORS_DIR / "domain-experts"
CHROMA_DIR = PROJECT_ROOT / "data" / "chroma"


class OpenAIConfig(BaseModel):
    api_key: str = os.getenv("OPENAI_API_KEY", "")
    router_model: str = "gpt-4o-mini"
    advisor_model: str = "gpt-4o"
    embedding_model: str = "text-embedding-3-small"


class ElevenLabsConfig(BaseModel):
    api_key: str = os.getenv("ELEVENLABS_API_KEY", "")
    model: str = "eleven_flash_v2_5"

    # Voice IDs for each advisor (to be configured)
    voices: dict = {
        # Council Advisors
        "stoic": "wSO34DbFKBGmeCNpJL5K",      # Updated voice
        "objectivist": "ErXwobaYiN019PkySvjV",  # Antoni - confident
        "zen": "EXAVITQu4vr4xnSDxMaL",         # Bella - serene
        "wartime": "pSfivq1mIHnYTVwluxnz",     # Updated voice
        "galactic": "pFZP5JQG7iQjIQuC4Bku",    # Lily - inspirational
        "asymmetric": "TX3LPaxmHKxFdv7VOQHJ",  # Liam - sharp
        # Domain Experts
        "greechan": "iP95p4xoKVk53GoZ742B",   # Chris - direct, encouraging
        "montalban": "onwK4e9ZLuTAKqWW03F9",  # Daniel - warm, practical
    }


class GmailConfig(BaseModel):
    client_id: str = os.getenv("GMAIL_CLIENT_ID", "")
    client_secret: str = os.getenv("GMAIL_CLIENT_SECRET", "")
    redirect_uri: str = os.getenv("GMAIL_REDIRECT_URI", "http://localhost:8000/auth/gmail/callback")


class Config(BaseModel):
    openai: OpenAIConfig = OpenAIConfig()
    elevenlabs: ElevenLabsConfig = ElevenLabsConfig()
    gmail: GmailConfig = GmailConfig()

    # RAG settings
    chunk_size: int = 500
    chunk_overlap: int = 50
    top_k_results: int = 5

    # Conversation settings
    max_conversation_turns: int = 20
    temperature: float = 0.7


# Global config instance
config = Config()


def validate_config() -> list[str]:
    """Validate that required API keys are set."""
    errors = []

    if not config.openai.api_key:
        errors.append("OPENAI_API_KEY not set")

    if not config.elevenlabs.api_key:
        errors.append("ELEVENLABS_API_KEY not set")

    return errors
