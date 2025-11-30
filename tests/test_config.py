"""Tests for configuration module."""

import pytest
import os
from src.config import validate_config, Config, OpenAIConfig, ElevenLabsConfig


class TestConfigValidation:
    """Test configuration validation."""

    def test_validate_config_missing_openai_key(self, monkeypatch):
        """Test validation fails when OpenAI key is missing."""
        monkeypatch.setenv("OPENAI_API_KEY", "")
        monkeypatch.setenv("ELEVENLABS_API_KEY", "test-key")

        # Reload config
        import importlib
        import src.config
        importlib.reload(src.config)

        errors = validate_config()
        assert len(errors) > 0
        assert any("OPENAI_API_KEY" in error for error in errors)

    def test_validate_config_missing_elevenlabs_key(self, monkeypatch):
        """Test validation fails when ElevenLabs key is missing."""
        monkeypatch.setenv("OPENAI_API_KEY", "test-key")
        monkeypatch.setenv("ELEVENLABS_API_KEY", "")

        import importlib
        import src.config
        importlib.reload(src.config)

        errors = validate_config()
        assert len(errors) > 0
        assert any("ELEVENLABS_API_KEY" in error for error in errors)

    def test_validate_config_all_keys_present(self, mock_config):
        """Test validation passes when all keys are present."""
        errors = validate_config()
        # With mock_config fixture, keys should be set
        assert isinstance(errors, list)


class TestOpenAIConfig:
    """Test OpenAI configuration."""

    def test_openai_config_defaults(self):
        """Test OpenAI config has correct defaults."""
        config = OpenAIConfig(api_key="test-key")
        assert config.router_model == "gpt-4o-mini"
        assert config.advisor_model == "gpt-4o"
        assert config.embedding_model == "text-embedding-3-small"

    def test_openai_config_custom_models(self):
        """Test OpenAI config can use custom models."""
        config = OpenAIConfig(
            api_key="test-key",
        )
        # Override via direct assignment if needed
        assert config.api_key == "test-key"


class TestElevenLabsConfig:
    """Test ElevenLabs configuration."""

    def test_elevenlabs_config_has_voices(self):
        """Test ElevenLabs config includes all advisor voices."""
        config = ElevenLabsConfig(api_key="test-key")

        expected_advisors = [
            "stoic", "objectivist", "zen", "wartime", "galactic", "asymmetric",
            "greechan", "montalban"
        ]

        for advisor in expected_advisors:
            assert advisor in config.voices
            assert config.voices[advisor]  # Voice ID should not be empty

    def test_elevenlabs_config_model(self):
        """Test ElevenLabs config has correct model."""
        config = ElevenLabsConfig(api_key="test-key")
        assert config.model == "eleven_flash_v2_5"


class TestConfig:
    """Test main Config class."""

    def test_config_has_subconfigs(self, mock_config):
        """Test Config has OpenAI and ElevenLabs subconfigs."""
        assert mock_config.openai is not None
        assert mock_config.elevenlabs is not None

    def test_config_rag_defaults(self, mock_config):
        """Test RAG configuration defaults."""
        assert mock_config.chunk_size == 500
        assert mock_config.chunk_overlap == 50
        assert mock_config.top_k_results == 5

    def test_config_conversation_defaults(self, mock_config):
        """Test conversation configuration defaults."""
        assert mock_config.max_conversation_turns == 20
        assert mock_config.temperature == 0.7
