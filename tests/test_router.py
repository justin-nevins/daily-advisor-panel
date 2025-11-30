"""Tests for router/Chief of Staff module."""

import pytest
import json
from unittest.mock import MagicMock, patch
from src.router import (
    ChiefOfStaff,
    RoutingDecision,
    CHIEF_OF_STAFF_PROMPT,
    get_router
)


class TestRoutingDecision:
    """Test RoutingDecision model."""

    def test_routing_decision_creation(self):
        """Test creating RoutingDecision instance."""
        decision = RoutingDecision(
            primary_advisor="stoic",
            secondary_advisor="zen",
            confidence=0.85,
            reasoning="This is a stress management query",
            situation_type="SITUATIONAL"
        )

        assert decision.primary_advisor == "stoic"
        assert decision.secondary_advisor == "zen"
        assert decision.confidence == 0.85
        assert decision.situation_type == "SITUATIONAL"

    def test_routing_decision_optional_secondary(self):
        """Test RoutingDecision with no secondary advisor."""
        decision = RoutingDecision(
            primary_advisor="stoic",
            confidence=0.9,
            reasoning="Strong match",
            situation_type="SITUATIONAL"
        )

        assert decision.primary_advisor == "stoic"
        assert decision.secondary_advisor is None


class TestChiefOfStaff:
    """Test ChiefOfStaff router."""

    @pytest.fixture
    def chief(self, mock_config):
        """Create ChiefOfStaff instance with mocked OpenAI."""
        with patch("src.router.OpenAI"):
            return ChiefOfStaff()

    def test_chief_of_staff_initialization(self, chief):
        """Test ChiefOfStaff initializes correctly."""
        assert chief.client is not None
        assert chief.advisors is not None

    def test_route_returns_routing_decision(self, chief, mock_openai):
        """Test route method returns RoutingDecision."""
        # Mock the OpenAI response
        mock_response = MagicMock()
        mock_response.choices[0].message.content = json.dumps({
            "primary_advisor": "stoic",
            "secondary_advisor": None,
            "confidence": 0.85,
            "reasoning": "This is a stress question",
            "situation_type": "SITUATIONAL"
        })

        chief.client.chat.completions.create = MagicMock(return_value=mock_response)

        decision = chief.route("I'm feeling overwhelmed with work stress")

        assert isinstance(decision, RoutingDecision)
        assert decision.primary_advisor == "stoic"
        assert decision.confidence == 0.85

    def test_route_with_context(self, chief, mock_openai):
        """Test route method with conversation context."""
        mock_response = MagicMock()
        mock_response.choices[0].message.content = json.dumps({
            "primary_advisor": "stoic",
            "secondary_advisor": "zen",
            "confidence": 0.9,
            "reasoning": "User is both stressed and needs clarity",
            "situation_type": "SITUATIONAL"
        })

        chief.client.chat.completions.create = MagicMock(return_value=mock_response)

        decision = chief.route(
            "What should I do next?",
            conversation_context="We were discussing burnout and work-life balance"
        )

        assert decision.primary_advisor == "stoic"
        assert decision.secondary_advisor == "zen"

    def test_route_uses_correct_model(self, chief, mock_openai):
        """Test route uses the configured router model."""
        mock_response = MagicMock()
        mock_response.choices[0].message.content = json.dumps({
            "primary_advisor": "stoic",
            "confidence": 0.8,
            "reasoning": "Test",
            "situation_type": "SITUATIONAL"
        })

        chief.client.chat.completions.create = MagicMock(return_value=mock_response)

        chief.route("Test query")

        # Verify the correct model was used
        call_kwargs = chief.client.chat.completions.create.call_args[1]
        assert call_kwargs["model"] == "gpt-4o-mini"

    def test_route_uses_json_response_format(self, chief, mock_openai):
        """Test route requests JSON response format."""
        mock_response = MagicMock()
        mock_response.choices[0].message.content = json.dumps({
            "primary_advisor": "stoic",
            "confidence": 0.8,
            "reasoning": "Test",
            "situation_type": "SITUATIONAL"
        })

        chief.client.chat.completions.create = MagicMock(return_value=mock_response)

        chief.route("Test query")

        call_kwargs = chief.client.chat.completions.create.call_args[1]
        assert call_kwargs.get("response_format", {}).get("type") == "json_object"

    def test_get_advisor_name(self, chief):
        """Test getting advisor display name."""
        name = chief.get_advisor_name("stoic")
        # Should return the name from ADVISOR_NAMES or the title-cased ID
        assert name is not None
        assert isinstance(name, str)

    def test_chief_of_staff_prompt_includes_advisors(self):
        """Test Chief of Staff prompt includes all advisors."""
        assert "Stoic" in CHIEF_OF_STAFF_PROMPT
        assert "Objectivist" in CHIEF_OF_STAFF_PROMPT
        assert "Zen" in CHIEF_OF_STAFF_PROMPT
        assert "Wartime" in CHIEF_OF_STAFF_PROMPT
        assert "Galactic" in CHIEF_OF_STAFF_PROMPT
        assert "Asymmetric" in CHIEF_OF_STAFF_PROMPT

    def test_chief_of_staff_prompt_includes_routing_layers(self):
        """Test Chief of Staff prompt includes routing logic layers."""
        assert "Layer 0" in CHIEF_OF_STAFF_PROMPT or "Emergency" in CHIEF_OF_STAFF_PROMPT
        assert "Layer 1" in CHIEF_OF_STAFF_PROMPT or "Domain Expert" in CHIEF_OF_STAFF_PROMPT
        assert "Layer 2" in CHIEF_OF_STAFF_PROMPT or "Situational" in CHIEF_OF_STAFF_PROMPT


class TestRouterSingleton:
    """Test router singleton pattern."""

    def test_get_router_returns_singleton(self):
        """Test get_router returns same instance."""
        with patch("src.router.OpenAI"):
            # Reset singleton
            import src.router
            src.router._chief_of_staff = None

            router1 = get_router()
            router2 = get_router()

            assert router1 is router2

    def test_get_router_initializes_on_first_call(self):
        """Test get_router initializes ChiefOfStaff on first call."""
        with patch("src.router.OpenAI"):
            import src.router
            src.router._chief_of_staff = None

            router = get_router()

            assert isinstance(router, ChiefOfStaff)


class TestRoutingScenarios:
    """Test realistic routing scenarios."""

    @pytest.fixture
    def chief(self, mock_config):
        """Create ChiefOfStaff instance."""
        with patch("src.router.OpenAI"):
            return ChiefOfStaff()

    def test_route_startup_question_to_greechan(self, chief, mock_openai):
        """Test startup questions route to Greechan."""
        mock_response = MagicMock()
        mock_response.choices[0].message.content = json.dumps({
            "primary_advisor": "greechan",
            "confidence": 0.95,
            "reasoning": "Founder-specific expertise needed",
            "situation_type": "DOMAIN_SPECIFIC"
        })

        chief.client.chat.completions.create = MagicMock(return_value=mock_response)

        decision = chief.route("How do I approach Series A fundraising?")

        assert decision.primary_advisor == "greechan"
        assert decision.situation_type == "DOMAIN_SPECIFIC"

    def test_route_stress_question_to_stoic(self, chief, mock_openai):
        """Test stress questions route to Stoic."""
        mock_response = MagicMock()
        mock_response.choices[0].message.content = json.dumps({
            "primary_advisor": "stoic",
            "confidence": 0.9,
            "reasoning": "Emotional resilience needed",
            "situation_type": "SITUATIONAL"
        })

        chief.client.chat.completions.create = MagicMock(return_value=mock_response)

        decision = chief.route("I'm feeling burnt out and overwhelmed")

        assert decision.primary_advisor == "stoic"

    def test_route_emergency_to_wartime(self, chief, mock_openai):
        """Test emergency scenarios route to Wartime."""
        mock_response = MagicMock()
        mock_response.choices[0].message.content = json.dumps({
            "primary_advisor": "wartime",
            "confidence": 1.0,
            "reasoning": "Existential threat requires wartime advisor",
            "situation_type": "EMERGENCY"
        })

        chief.client.chat.completions.create = MagicMock(return_value=mock_response)

        decision = chief.route("We're facing a hostile takeover threat")

        assert decision.primary_advisor == "wartime"
        assert decision.situation_type == "EMERGENCY"
