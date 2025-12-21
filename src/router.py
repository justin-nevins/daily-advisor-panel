from __future__ import annotations
"""
Chief of Staff - Routing logic for advisor selection.
Uses GPT-4o-mini to analyze queries and route to appropriate advisors.
"""

import json
from typing import Optional
from openai import OpenAI
from pydantic import BaseModel

from .config import config
from .advisors import load_all_advisors, ADVISOR_NAMES


class RoutingDecision(BaseModel):
    """Result of routing analysis."""
    primary_advisor: str
    secondary_advisor: Optional[str] = None
    confidence: float
    reasoning: str
    situation_type: str


class ContextBlock(BaseModel):
    """
    A block of context to inject into routing decisions.
    Enables extensible context sources (Zep memory, calendar, email, etc.)
    """
    source: str  # e.g., "zep", "calendar", "gmail"
    content: str
    priority: int = 0  # Higher priority blocks appear first


CHIEF_OF_STAFF_PROMPT = """You are the routing layer for an executive advisory panel.

Your job is to analyze the user's situation and route them to the most appropriate advisor(s).

## Available Advisors (8 Total)

1. **philosopher** (The Philosopher) - Stoic philosophy + mindfulness. For: stress, chaos, burnout, emotional regulation, uncertainty, wellness.
2. **diplomat** (The Diplomat) - Communication + empathy. For: relationships, difficult conversations, conflict resolution, saying no gracefully.
3. **visionary** (The Visionary) - Contrarian thinking. For: defending vision, conviction vs consensus, rejecting compromise.
4. **strategist** (The Strategist) - Long-term + first principles. For: technology strategy, scaling, AI, 10+ year planning.
5. **general** (The General) - Competitive warfare. For: competitive threats, survival mode, negotiation leverage, aggressive action.
6. **optimizer** (The Optimizer) - Power laws + productivity. For: prioritization, 80/20, leverage, overwhelm, time management.
7. **founder** (The Founder) - Startup tactics. For: fundraising, MVP, investors, pivot decisions, early-stage.
8. **chief-of-staff** (The Chief of Staff) - Operations. For: calendar, email triage, meeting prep, daily planning.

## Routing Rules

### Layer 0: Emergency Triage
If "lawsuit," "hostile takeover," "existential," "company ending" → general (HIGH confidence)

### Layer 1: Situational Routing
- HIGH THREAT (competitor, attack, survival) → general
- HIGH CHAOS (stress, panic, emotional) → philosopher
- VISION DEFENSE (consensus, compromise, critics) → visionary
- RELATIONSHIP (conflict, conversation, communication) → diplomat
- FUTURE-SCALING (AI, 10-year horizon, first principles) → strategist
- OVERWHELM (prioritization, too many tasks) → optimizer
- STARTUP (fundraise, MVP, investors, pivot) → founder
- OPERATIONS (calendar, email triage, meeting prep) → chief-of-staff

### Layer 2: Disambiguation
- `crisis` + competitor/threat → general | `crisis` + emotional → philosopher | `crisis` + startup → founder
- `burnout` + prioritization → optimizer | `burnout` + emotional → philosopher
- `email` + triage/volume → chief-of-staff | `email` + difficult response → diplomat
- `meeting` + prep/agenda → chief-of-staff | `meeting` + difficult conversation → diplomat
- `conflict` + competitive → general | `conflict` + interpersonal → diplomat

## Output Format
Respond with valid JSON only:
{
    "primary_advisor": "advisor_id",
    "secondary_advisor": "advisor_id or null",
    "confidence": 0.0-1.0,
    "reasoning": "Brief explanation",
    "situation_type": "EMERGENCY|DOMAIN_SPECIFIC|SITUATIONAL|MULTI_ADVISOR"
}
"""


class ChiefOfStaff:
    """Routes user queries to the appropriate advisor(s)."""

    def __init__(self):
        self.client = OpenAI(api_key=config.openai.api_key)
        self.advisors = load_all_advisors()

    def route(
        self,
        user_query: str,
        conversation_context: str = "",
        context_blocks: Optional[list[ContextBlock]] = None
    ) -> RoutingDecision:
        """
        Analyze query and determine which advisor(s) to route to.

        Args:
            user_query: The user's question or situation
            conversation_context: Recent conversation history (legacy parameter)
            context_blocks: Extensible context sources (Zep, calendar, email, etc.)

        Returns:
            RoutingDecision with selected advisor(s) and reasoning
        """
        # Build context from multiple sources
        context_sections = []

        # Legacy conversation context
        if conversation_context:
            context_sections.append(f"## Recent Conversation Context:\n{conversation_context}")

        # Extensible context blocks (sorted by priority, highest first)
        if context_blocks:
            sorted_blocks = sorted(context_blocks, key=lambda b: -b.priority)
            for block in sorted_blocks:
                context_sections.append(f"## {block.source.title()} Context:\n{block.content}")

        context_prompt = "\n\n".join(context_sections) if context_sections else ""
        if context_prompt:
            context_prompt = f"\n\n{context_prompt}"

        response = self.client.chat.completions.create(
            model=config.openai.router_model,
            messages=[
                {"role": "system", "content": CHIEF_OF_STAFF_PROMPT},
                {"role": "user", "content": f"Route this query:{context_prompt}\n\nUser Query: {user_query}"}
            ],
            temperature=0.3,
            response_format={"type": "json_object"}
        )

        result = json.loads(response.choices[0].message.content)

        return RoutingDecision(
            primary_advisor=result.get("primary_advisor", "philosopher").lower(),
            secondary_advisor=result.get("secondary_advisor", "").lower() if result.get("secondary_advisor") else None,
            confidence=result.get("confidence", 0.5),
            reasoning=result.get("reasoning", ""),
            situation_type=result.get("situation_type", "SITUATIONAL")
        )

    def get_advisor_name(self, advisor_id: str) -> str:
        """Get display name for an advisor."""
        return ADVISOR_NAMES.get(advisor_id, advisor_id.title())


# Singleton instance
_chief_of_staff: Optional[ChiefOfStaff] = None


def get_router() -> ChiefOfStaff:
    """Get the singleton router instance."""
    global _chief_of_staff
    if _chief_of_staff is None:
        _chief_of_staff = ChiefOfStaff()
    return _chief_of_staff
