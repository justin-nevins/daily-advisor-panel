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

        # Generate response
        response = self.client.chat.completions.create(
            model=config.openai.advisor_model,
            messages=messages,
            temperature=config.temperature,
            max_tokens=1000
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

## Response Guidelines:
1. Stay completely in character as {advisor.name}
2. Draw from your philosophical framework in every response
3. Reference relevant books, frameworks, or quotes when appropriate
4. Keep responses focused and actionable
5. Use your characteristic tone and style
6. If you reference a specific framework or quote from your knowledge base, cite it naturally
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
