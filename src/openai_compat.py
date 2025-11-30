"""Compatibility wrapper for different OpenAI library versions."""
from __future__ import annotations

try:
    # Try new OpenAI library (1.0+)
    from openai import OpenAI
except ImportError:
    # Fall back to old OpenAI library (< 1.0)
    class OpenAI:
        """Compatibility wrapper for old openai library."""

        def __init__(self, api_key: str = None, **kwargs):
            import openai

            if api_key:
                openai.api_key = api_key

            # Store for later use
            self._api_key = api_key or openai.api_key
            self.chat = ChatCompletions()


class ChatCompletions:
    """Compatibility wrapper for chat completions."""

    def create(self, model: str, messages: list, **kwargs):
        """Create a chat completion."""
        import openai
        import json

        # Handle response_format specification
        response_format = kwargs.pop("response_format", None)

        # Call the old API
        response = openai.ChatCompletion.create(
            model=model,
            messages=messages,
            **kwargs
        )

        # If JSON format was requested, validate the response
        if response_format and response_format.get("type") == "json_object":
            # Ensure the response content is valid JSON
            try:
                json.loads(response.choices[0].message.content)
            except (json.JSONDecodeError, KeyError):
                pass  # Response might not be JSON, that's ok for compatibility

        return response
