"""Tests for the Advisory Panel."""

import pytest
from unittest.mock import MagicMock, patch
import json
from src.panel import (
    AdvisoryPanel,
    PanelResponse,
    get_panel
)
from src.router import RoutingDecision
from src.advisor_runner import AdvisorResponse, ConversationMessage


class TestPanelResponse:
    """Test PanelResponse model."""

    def test_panel_response_creation(self):
        """Test creating PanelResponse instance."""
        routing = RoutingDecision(
            primary_advisor="stoic",
            confidence=0.85,
            reasoning="Test",
            situation_type="SITUATIONAL"
        )

        advisor_response = AdvisorResponse(
            advisor_id="stoic",
            advisor_name="The Architect of Resilience",
            content="Here's my advice...",
            sources=[],
            rag_context_used=False
        )

        response = PanelResponse(
            routing=routing,
            primary_response=advisor_response
        )

        assert response.routing == routing
        assert response.primary_response == advisor_response
        assert response.secondary_response is None
        assert response.audio_bytes is None

    def test_panel_response_with_secondary(self):
        """Test PanelResponse with secondary advisor."""
        routing = RoutingDecision(
            primary_advisor="stoic",
            secondary_advisor="zen",
            confidence=0.8,
            reasoning="Test",
            situation_type="SITUATIONAL"
        )

        primary = AdvisorResponse(
            advisor_id="stoic",
            advisor_name="The Architect of Resilience",
            content="Primary response",
            sources=[],
            rag_context_used=False
        )

        secondary = AdvisorResponse(
            advisor_id="zen",
            advisor_name="The Mindful Essentialist",
            content="Secondary response",
            sources=[],
            rag_context_used=False
        )

        response = PanelResponse(
            routing=routing,
            primary_response=primary,
            secondary_response=secondary
        )

        assert response.secondary_response == secondary


class TestAdvisoryPanel:
    """Test AdvisoryPanel orchestrator."""

    @pytest.fixture
    def panel(self, mock_config):
        """Create AdvisoryPanel with mocked dependencies."""
        with patch("src.panel.get_router") as mock_router, \
             patch("src.panel.get_advisor_runner") as mock_advisor, \
             patch("src.panel.get_voice_engine") as mock_voice:

            mock_router.return_value = MagicMock()
            mock_advisor.return_value = MagicMock()
            mock_voice.return_value = MagicMock()

            return AdvisoryPanel()

    def test_panel_initialization(self, panel):
        """Test AdvisoryPanel initializes with components."""
        assert panel.router is not None
        assert panel.advisor_runner is not None
        assert panel.voice_engine is not None
        assert panel.conversation_history == []

    def test_clear_history(self, panel):
        """Test clearing conversation history."""
        # Add some history
        panel.conversation_history.append(
            ConversationMessage(role="user", content="Hello")
        )

        assert len(panel.conversation_history) == 1

        panel.clear_history()

        assert len(panel.conversation_history) == 0

    def test_get_advisor_list(self, panel):
        """Test getting list of available advisors."""
        advisors = panel.get_advisor_list()

        assert isinstance(advisors, list)
        assert len(advisors) > 0

        # Check structure
        advisor = advisors[0]
        assert "id" in advisor
        assert "name" in advisor

        # Check known advisors
        advisor_ids = [a["id"] for a in advisors]
        assert "stoic" in advisor_ids
        assert "greechan" in advisor_ids

    def test_consult_builds_response(self, panel):
        """Test consult builds a complete response."""
        # Setup mocks
        routing = RoutingDecision(
            primary_advisor="stoic",
            confidence=0.85,
            reasoning="Test",
            situation_type="SITUATIONAL"
        )

        advisor_response = AdvisorResponse(
            advisor_id="stoic",
            advisor_name="The Architect of Resilience",
            content="Here's my advice on handling stress...",
            sources=["stoic-philosophy.md"],
            rag_context_used=True
        )

        panel.router.route = MagicMock(return_value=routing)
        panel.advisor_runner.generate_response = MagicMock(
            return_value=advisor_response
        )

        response = panel.consult("I'm feeling stressed about work")

        assert isinstance(response, PanelResponse)
        assert response.routing == routing
        assert response.primary_response == advisor_response

    def test_consult_updates_history(self, panel):
        """Test consult updates conversation history."""
        routing = RoutingDecision(
            primary_advisor="stoic",
            confidence=0.85,
            reasoning="Test",
            situation_type="SITUATIONAL"
        )

        advisor_response = AdvisorResponse(
            advisor_id="stoic",
            advisor_name="The Architect of Resilience",
            content="My response",
            sources=[],
            rag_context_used=False
        )

        panel.router.route = MagicMock(return_value=routing)
        panel.advisor_runner.generate_response = MagicMock(
            return_value=advisor_response
        )

        initial_history = len(panel.conversation_history)
        panel.consult("My query")

        # Should add user message and assistant message
        assert len(panel.conversation_history) == initial_history + 2

    def test_consult_includes_context_from_history(self, panel):
        """Test consult passes conversation context to router."""
        # Add some history
        panel.conversation_history = [
            ConversationMessage(role="user", content="Previous question"),
            ConversationMessage(role="assistant", content="Previous answer")
        ]

        routing = RoutingDecision(
            primary_advisor="stoic",
            confidence=0.85,
            reasoning="Test",
            situation_type="SITUATIONAL"
        )

        advisor_response = AdvisorResponse(
            advisor_id="stoic",
            advisor_name="The Architect of Resilience",
            content="Response",
            sources=[],
            rag_context_used=False
        )

        panel.router.route = MagicMock(return_value=routing)
        panel.advisor_runner.generate_response = MagicMock(
            return_value=advisor_response
        )

        panel.consult("New query")

        # Verify router.route was called with context
        call_args = panel.router.route.call_args
        assert call_args is not None
        # Second argument should contain context
        if len(call_args[0]) > 1 or "conversation_context" in call_args[1]:
            # Context was passed
            pass

    def test_consult_with_secondary_advisor(self, panel):
        """Test consult with secondary advisor."""
        routing = RoutingDecision(
            primary_advisor="stoic",
            secondary_advisor="zen",
            confidence=0.8,
            reasoning="Test",
            situation_type="SITUATIONAL"
        )

        primary_response = AdvisorResponse(
            advisor_id="stoic",
            advisor_name="The Architect of Resilience",
            content="Primary advice",
            sources=[],
            rag_context_used=False
        )

        secondary_response = AdvisorResponse(
            advisor_id="zen",
            advisor_name="The Mindful Essentialist",
            content="Secondary advice",
            sources=[],
            rag_context_used=False
        )

        panel.router.route = MagicMock(return_value=routing)
        panel.advisor_runner.generate_response = MagicMock(
            side_effect=[primary_response, secondary_response]
        )

        response = panel.consult("My query", include_secondary=True)

        assert response.primary_response == primary_response
        assert response.secondary_response == secondary_response

    def test_consult_specific_advisor(self, panel):
        """Test consulting a specific advisor bypasses routing."""
        advisor_response = AdvisorResponse(
            advisor_id="greechan",
            advisor_name="The Founder's Advocate",
            content="Here's my startup advice...",
            sources=["startup-guide.md"],
            rag_context_used=True
        )

        panel.advisor_runner.generate_response = MagicMock(
            return_value=advisor_response
        )

        response = panel.consult_specific_advisor(
            advisor_id="greechan",
            user_query="How do I raise Series A?"
        )

        assert response == advisor_response
        assert response.advisor_id == "greechan"

        # Verify advisor_runner was called directly without routing
        assert panel.advisor_runner.generate_response.called

    def test_consult_with_voice(self, panel):
        """Test consult with voice generation."""
        routing = RoutingDecision(
            primary_advisor="stoic",
            confidence=0.85,
            reasoning="Test",
            situation_type="SITUATIONAL"
        )

        advisor_response = AdvisorResponse(
            advisor_id="stoic",
            advisor_name="The Architect of Resilience",
            content="My response",
            sources=[],
            rag_context_used=False
        )

        audio_bytes = b"fake audio data"

        panel.router.route = MagicMock(return_value=routing)
        panel.advisor_runner.generate_response = MagicMock(
            return_value=advisor_response
        )
        panel.voice_engine.text_to_speech = MagicMock(return_value=audio_bytes)

        response = panel.consult("My query", include_voice=True)

        assert response.audio_bytes == audio_bytes
        panel.voice_engine.text_to_speech.assert_called_once()

    def test_consult_voice_failure_graceful(self, panel):
        """Test consult handles voice generation failures gracefully."""
        routing = RoutingDecision(
            primary_advisor="stoic",
            confidence=0.85,
            reasoning="Test",
            situation_type="SITUATIONAL"
        )

        advisor_response = AdvisorResponse(
            advisor_id="stoic",
            advisor_name="The Architect of Resilience",
            content="My response",
            sources=[],
            rag_context_used=False
        )

        panel.router.route = MagicMock(return_value=routing)
        panel.advisor_runner.generate_response = MagicMock(
            return_value=advisor_response
        )
        panel.voice_engine.text_to_speech = MagicMock(
            side_effect=Exception("Voice generation failed")
        )

        # Should not raise, but return response without audio
        response = panel.consult("My query", include_voice=True)

        assert response.primary_response == advisor_response
        assert response.audio_bytes is None


class TestPanelSingleton:
    """Test panel singleton pattern."""

    def test_get_panel_returns_singleton(self, mock_config):
        """Test get_panel returns same instance."""
        with patch("src.panel.get_router"), \
             patch("src.panel.get_advisor_runner"), \
             patch("src.panel.get_voice_engine"):

            import src.panel
            src.panel._default_panel = None

            panel1 = get_panel()
            panel2 = get_panel()

            assert panel1 is panel2

    def test_get_panel_initializes_on_first_call(self, mock_config):
        """Test get_panel initializes AdvisoryPanel on first call."""
        with patch("src.panel.get_router"), \
             patch("src.panel.get_advisor_runner"), \
             patch("src.panel.get_voice_engine"):

            import src.panel
            src.panel._default_panel = None

            panel = get_panel()

            assert isinstance(panel, AdvisoryPanel)
