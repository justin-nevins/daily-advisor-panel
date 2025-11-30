"""Shared test fixtures and configurations."""

import pytest
import os
from unittest.mock import MagicMock, patch
from pathlib import Path


@pytest.fixture
def mock_openai():
    """Mock OpenAI client."""
    with patch("src.router.OpenAI") as mock:
        client = MagicMock()
        mock.return_value = client
        yield client


@pytest.fixture
def mock_config(monkeypatch):
    """Mock configuration with test values."""
    monkeypatch.setenv("OPENAI_API_KEY", "test-openai-key")
    monkeypatch.setenv("ELEVENLABS_API_KEY", "test-elevenlabs-key")

    # Reload config to pick up new env vars
    import importlib
    import src.config
    importlib.reload(src.config)

    yield src.config.config


@pytest.fixture
def mock_routing_response():
    """Mock routing response from OpenAI."""
    return {
        "primary_advisor": "stoic",
        "secondary_advisor": None,
        "confidence": 0.85,
        "reasoning": "This is a stress management question",
        "situation_type": "SITUATIONAL"
    }


@pytest.fixture
def mock_advisor_response():
    """Mock advisor response."""
    return {
        "advisor_id": "stoic",
        "advisor_name": "The Architect of Resilience",
        "content": "Here is my advice on handling stress...",
        "sources": ["stoic-philosophy.md"],
        "confidence": 0.8
    }


@pytest.fixture
def sample_prompt_md():
    """Sample prompt.md file content."""
    return """# The Stoic Advisor

**Name:** The Architect of Resilience
**Archetype:** Stoic Philosopher
**Philosophy:** Neo-Stoic philosophy for modern challenges

## System Prompt

> You are the Stoic Advisor, embodying Neo-Stoic philosophy.
> Your role is to help executives navigate stress, chaos, and uncertainty
> through rational thinking and emotional resilience.
> Focus on what is within their control.

## Expertise Areas

- Stress management and emotional resilience
- Managing chaos and uncertainty
- Decision-making under pressure
- Work-life balance

**Keywords:** stress, chaos, burnout, emotional, resilience, control
"""


@pytest.fixture
def temp_advisor_dir(tmp_path):
    """Create a temporary advisor directory structure for testing."""
    # Create council director
    council_dir = tmp_path / "council" / "stoic"
    council_dir.mkdir(parents=True)

    prompt_file = council_dir / "prompt.md"
    prompt_file.write_text("""# The Stoic Advisor

**Name:** The Architect of Resilience
**Archetype:** Stoic Philosopher
**Philosophy:** Neo-Stoic philosophy

## System Prompt

> You are the Stoic Advisor.
> Help executives navigate stress through rational thinking.

## Expertise Areas

- Stress management
- Emotional resilience

**Keywords:** stress, chaos, burnout
""")

    return tmp_path
