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


CHIEF_OF_STAFF_PROMPT = """You are the Chief of Staff, a meta-routing agent for an executive advisory panel.

Your job is to analyze the user's situation and route them to the most appropriate advisor(s).

## Available Advisors

### Council Advisors (Situational/Emotional)
1. **Stoic** (The Architect of Resilience) - Neo-Stoic philosophy. For: stress, chaos, burnout, emotional regulation, uncertainty.
2. **Objectivist** (The Prime Mover) - Objectivism. For: vision vs consensus, defending ideas, bureaucracy, conviction.
3. **Zen** (The Mindful Essentialist) - Zen philosophy. For: product design, UX, empathy, simplification, creative blocks.
4. **Wartime** (The Wartime General) - Realpolitik. For: competitive threats, survival mode, negotiation leverage, aggressive action.
5. **Galactic** (The Galactic Engineer) - Techno-optimism. For: technology strategy, first principles, scaling, long-term vision, AI.
6. **Asymmetric** (The Asymmetric Strategist) - Power laws. For: prioritization, 80/20, leverage, overwhelm, productivity.

### Domain Experts (Specialized Knowledge)
7. **Greechan** (The Founder's Advocate) - Startup expertise. For: fundraising, MVP, investors, founder psychology.
8. **Montalban** (The Mindful Technologist) - Wellness-tech. For: corporate wellness, healthcare burnout, mindfulness programs, AI ethics.

## Routing Rules

### Layer 0: Emergency Triage
If "lawsuit," "hostile takeover," "existential," "company ending" → Wartime (HIGH confidence)

### Layer 1: Domain Expert Check (FIRST)
- Startup/founder context → Greechan
- Wellness/mindfulness/healthcare burnout → Montalban

### Layer 2: Situational Routing
- HIGH THREAT (competitor, attack, survival) → Wartime
- HIGH CHAOS (stress, panic, emotional) → Stoic
- STAGNATION (bureaucracy, consensus, losing conviction) → Objectivist
- COMPLEXITY (design, features, empathy needed) → Zen
- FUTURE-SCALING (AI, 10-year horizon, first principles) → Galactic
- OVERWHELM (prioritization, too many tasks) → Asymmetric

### Layer 3: Disambiguation
- `crisis` + competitor/threat → Wartime | `crisis` + emotional → Stoic
- `burnout` + healthcare → Montalban | `burnout` + prioritization → Asymmetric | `burnout` + emotional → Stoic
- `focus` + product design → Zen | `focus` + startup → Greechan | `focus` + tasks → Asymmetric
- `AI` + ethics/bias → Montalban | `AI` + scaling → Galactic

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
            primary_advisor=result.get("primary_advisor", "stoic").lower(),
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
