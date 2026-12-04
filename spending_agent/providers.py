"""LLM provider interface.

The agent works with any provider that can complete a text prompt.
- ``AnthropicProvider`` calls the Anthropic API (needs the optional
  ``anthropic`` package and ANTHROPIC_API_KEY). Used in LLM mode.
- Demo mode never calls an LLM at all: the planner and composer fall back
  to deterministic rules, so the repo runs out of the box with no key.
"""
from __future__ import annotations

import os
from typing import Protocol


class LLMProvider(Protocol):
    def complete(self, prompt: str) -> str:
        """Return the model's completion for a prompt."""
        ...


class AnthropicProvider:
    """Anthropic Messages API provider (lazy import; optional dependency)."""

    def __init__(self, model: str = "claude-sonnet-4-20250514", max_tokens: int = 1024):
        self.model = model
        self.max_tokens = max_tokens
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY is not set")
        try:
            import anthropic  # type: ignore[import]
        except ImportError as exc:
            raise ImportError(
                "The 'anthropic' package is not installed. "
                "Install it with: pip install 'spending-agent[llm]'"
            ) from exc
        self._client = anthropic.Anthropic(api_key=api_key)

    def complete(self, prompt: str) -> str:
        message = self._client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(
            block.text for block in message.content if block.type == "text"
        ).strip()
