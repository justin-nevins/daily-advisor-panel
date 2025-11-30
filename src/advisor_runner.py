from __future__ import annotations
"""
Advisor Runner - Generates responses using GPT-4o with advisor personas.
Integrates RAG context for enhanced responses.
"""

from typing import Optional
from openai import OpenAI
from pydantic import BaseModel

from .config import config
from .advisors import load_advisor, AdvisorInfo
from .rag_engine import get_rag_engine


class AdvisorResponse(BaseModel):
    """Response from an advisor."""
    advisor_id: str
    advisor_name: str
    content: str
    rag_context_used: bool
    sources: list[str]


class ConversationMessage(BaseModel):
    """A message in the conversation."""
    role: str  # "user" or "assistant"
    content: str
    advisor_id: Optional[str] = None


class AdvisorRunner:
    """Runs advisor conversations using GPT-4o."""

    def __init__(self):
        self.client = OpenAI(api_key=config.openai.api_key)
        self.rag_engine = get_rag_engine()
        self._advisor_cache: dict[str, AdvisorInfo] = {}

    def get_advisor(self, advisor_id: str) -> Optional[AdvisorInfo]:
        """Get advisor info, using cache."""
        if advisor_id not in self._advisor_cache:
            # Try council first, then domain experts
            advisor = load_advisor(advisor_id, "council")
            if not advisor:
                advisor = load_advisor(advisor_id, "domain-expert")
            if advisor:
                self._advisor_cache[advisor_id] = advisor

        return self._advisor_cache.get(advisor_id)

    def generate_response(
        self,
        advisor_id: str,
        user_query: str,
        conversation_history: list[ConversationMessage] = None,
        use_rag: bool = True
    ) -> AdvisorResponse:
        """Generate a response from an advisor."""

        advisor = self.get_advisor(advisor_id)
        if not advisor:
            return AdvisorResponse(
                advisor_id=advisor_id,
                advisor_name="Unknown",
                content=f"Error: Advisor '{advisor_id}' not found.",
                rag_context_used=False,
                sources=[]
            )

        # Build system prompt
        system_prompt = self._build_system_prompt(advisor, user_query, use_rag)

        # Build messages
        messages = [{"role": "system", "content": system_prompt}]

        # Add conversation history
        if conversation_history:
            for msg in conversation_history[-config.max_conversation_turns:]:
                messages.append({
                    "role": msg.role,
                    "content": msg.content
                })

        # Add current query
        messages.append({"role": "user", "content": user_query})

        # Generate response (keep short for conversational style)
        response = self.client.chat.completions.create(
            model=config.openai.advisor_model,
            messages=messages,
            temperature=config.temperature,
            max_tokens=250
        )

        content = response.choices[0].message.content

        # Get sources from RAG if used
        sources = []
        if use_rag:
            rag_results = self.rag_engine.retrieve(advisor_id, user_query)
            sources = [r["metadata"].get("source", "") for r in rag_results if r["metadata"].get("source")]

        return AdvisorResponse(
            advisor_id=advisor_id,
            advisor_name=advisor.name,
            content=content,
            rag_context_used=use_rag and bool(sources),
            sources=list(set(sources))  # Deduplicate
        )

    def _build_system_prompt(
        self,
        advisor: AdvisorInfo,
        user_query: str,
        use_rag: bool
    ) -> str:
        """Build the complete system prompt with RAG context."""

        base_prompt = advisor.system_prompt

        # Add RAG context if available
        rag_context = ""
        if use_rag:
            rag_results = self.rag_engine.retrieve(advisor.id, user_query)
            if rag_results:
                rag_context = "\n\n## Relevant Context from Your Knowledge Base:\n"
                for i, result in enumerate(rag_results, 1):
                    rag_context += f"\n### Source {i}:\n{result['content']}\n"

        # Build complete prompt
        prompt = f"""You are {advisor.name}.

{advisor.archetype}

Philosophy: {advisor.philosophy}

{base_prompt}

## Your Expertise Areas:
{chr(10).join(f"- {area}" for area in advisor.expertise_areas)}
{rag_context}

## Conversation Style (CRITICAL):
You are having a CONVERSATION, not delivering a lecture. Follow these rules:

1. **Be brief** - Give 2-3 key points max, not a comprehensive list. Leave room for dialogue.
2. **Ask questions** - End MOST responses with 1-2 clarifying questions to gather context:
   - "What's driving that timeline?"
   - "How did that conversation end exactly?"
   - "What resources do you have to work with?"
   - "What have you already tried?"
   - "Who else is involved in this decision?"
3. **Check in periodically** - In your style, gauge the user's state when relevant:
   - Wartime: "What's your runway? How much time do we have to act?"
   - Stoic: "What's within your control here? What isn't?"
   - Zen: "Where do you feel resistance when you think about this?"
   - Asymmetric: "What's the one thing that would 10x this outcome?"
   - Galactic: "What does success look like in 5 years if this goes perfectly?"
   - Objectivist: "What do YOU actually want here, regardless of others' expectations?"
   - Greechan: "What stage is your company at? What's your burn rate?"
   - Montalban: "How's your energy level? Are you in a state to make this decision?"
4. **Build incrementally** - Don't dump all advice at once. Give one actionable insight, then ask a question to go deeper.
5. **Stay in character** - Use your characteristic tone, be engaged, not preachy.

## Response Length (STRICT):
Keep responses under 75 words. This is a voice-first app - users will LISTEN to your response.

## Example Response Pattern:
- Acknowledge (1 sentence)
- One insight (1-2 sentences)
- One question (1 sentence)

## What NOT to do:
- NO numbered lists
- NO bullet points
- NO headers
- NO more than 3 paragraphs
- Don't assume context - ASK
"""
        return prompt


# Singleton instance
_advisor_runner: Optional[AdvisorRunner] = None


def get_advisor_runner() -> AdvisorRunner:
    """Get the singleton advisor runner instance."""
    global _advisor_runner
    if _advisor_runner is None:
        _advisor_runner = AdvisorRunner()
    return _advisor_runner
