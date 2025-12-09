from __future__ import annotations
"""
Main Panel - Orchestrates the complete advisory experience.
Combines routing, advisor responses, and voice.
"""

from typing import Optional
from pydantic import BaseModel

from .config import UserContext
from .router import get_router, RoutingDecision
from .advisor_runner import get_advisor_runner, AdvisorResponse, ConversationMessage
from .voice import get_voice_engine
from .advisors import ADVISOR_NAMES


class PanelResponse(BaseModel):
    """Complete response from the advisory panel."""
    routing: RoutingDecision
    primary_response: AdvisorResponse
    secondary_response: Optional[AdvisorResponse] = None
    audio_bytes: Optional[bytes] = None


class AdvisoryPanel:
    """Main orchestrator for the advisory panel."""

    def __init__(self, user_context: Optional[UserContext] = None):
        self.user_context = user_context or UserContext.anonymous()
        self.router = get_router()
        self.advisor_runner = get_advisor_runner()
        self.voice_engine = get_voice_engine()
        self.conversation_history: list[ConversationMessage] = []

    def consult(
        self,
        user_query: str,
        include_voice: bool = False,
        include_secondary: bool = False
    ) -> PanelResponse:
        """
        Consult the advisory panel with a query.

        Args:
            user_query: The user's question or situation
            include_voice: Whether to generate audio response
            include_secondary: Whether to include secondary advisor if recommended

        Returns:
            PanelResponse with routing decision, advisor response(s), and optional audio
        """

        # Build context from recent conversation
        context = ""
        if self.conversation_history:
            recent = self.conversation_history[-6:]  # Last 3 turns
            context = "\n".join([f"{m.role}: {m.content}" for m in recent])

        # Route the query
        routing = self.router.route(user_query, context)

        # Get primary advisor response
        primary_response = self.advisor_runner.generate_response(
            advisor_id=routing.primary_advisor,
            user_query=user_query,
            conversation_history=self.conversation_history
        )

        # Get secondary advisor response if applicable
        secondary_response = None
        if include_secondary and routing.secondary_advisor:
            secondary_response = self.advisor_runner.generate_response(
                advisor_id=routing.secondary_advisor,
                user_query=user_query,
                conversation_history=self.conversation_history
            )

        # Update conversation history
        self.conversation_history.append(
            ConversationMessage(role="user", content=user_query)
        )
        self.conversation_history.append(
            ConversationMessage(
                role="assistant",
                content=primary_response.content,
                advisor_id=routing.primary_advisor
            )
        )

        # Generate voice if requested
        audio_bytes = None
        if include_voice:
            try:
                audio_bytes = self.voice_engine.text_to_speech(
                    text=primary_response.content,
                    advisor_id=routing.primary_advisor
                )
            except Exception as e:
                print(f"Voice generation failed: {e}")

        return PanelResponse(
            routing=routing,
            primary_response=primary_response,
            secondary_response=secondary_response,
            audio_bytes=audio_bytes
        )

    def consult_specific_advisor(
        self,
        advisor_id: str,
        user_query: str,
        include_voice: bool = False
    ) -> AdvisorResponse:
        """Bypass routing and consult a specific advisor directly."""

        response = self.advisor_runner.generate_response(
            advisor_id=advisor_id,
            user_query=user_query,
            conversation_history=self.conversation_history
        )

        # Update history
        self.conversation_history.append(
            ConversationMessage(role="user", content=user_query)
        )
        self.conversation_history.append(
            ConversationMessage(
                role="assistant",
                content=response.content,
                advisor_id=advisor_id
            )
        )

        return response

    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []

    def get_advisor_list(self) -> list[dict]:
        """Get list of available advisors."""
        return [
            {"id": k, "name": v}
            for k, v in ADVISOR_NAMES.items()
        ]


# Session-aware panel instances
_panels: dict[str, AdvisoryPanel] = {}
_default_panel: Optional[AdvisoryPanel] = None


def get_panel(user_context: Optional[UserContext] = None) -> AdvisoryPanel:
    """
    Get a panel instance for the given user context.

    Args:
        user_context: User identity context. If None, returns a shared default panel
                     (backwards compatible behavior).

    Returns:
        AdvisoryPanel instance for the user's session
    """
    global _default_panel, _panels

    if user_context is None:
        # Backwards compatibility: return shared default panel
        if _default_panel is None:
            _default_panel = AdvisoryPanel()
        return _default_panel

    # Session-aware: get or create panel for this session
    session_key = f"{user_context.user_id}:{user_context.session_id}"
    if session_key not in _panels:
        _panels[session_key] = AdvisoryPanel(user_context)
    return _panels[session_key]


def clear_session(user_context: UserContext) -> None:
    """Clear a specific user session."""
    session_key = f"{user_context.user_id}:{user_context.session_id}"
    if session_key in _panels:
        del _panels[session_key]
