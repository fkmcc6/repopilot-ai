from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Protocol


class TextGenerator(Protocol):
    def complete(self, prompt: str) -> str:
        """Return a generated text completion."""


@dataclass
class LocalTemplateGenerator:
    """Offline fallback used when no external LLM is configured."""

    prefix: str = "Local rules engine"

    def complete(self, prompt: str) -> str:
        important_lines = [line.strip() for line in prompt.splitlines() if line.strip()][:5]
        if not important_lines:
            return f"{self.prefix}: no context was provided."
        return f"{self.prefix}: " + " | ".join(important_lines)


class OpenAITextGenerator:
    """Small optional adapter for production deployments."""

    def __init__(self, model: str = "gpt-4.1-mini"):
        self.model = model
        try:
            from openai import OpenAI
        except ImportError as exc:  # pragma: no cover - optional dependency
            raise RuntimeError("Install repopilot-ai[llm] to use OpenAITextGenerator.") from exc
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def complete(self, prompt: str) -> str:  # pragma: no cover - requires external API
        response = self.client.responses.create(
            model=self.model,
            input=prompt,
            temperature=0.2,
        )
        return response.output_text


def build_generator(use_llm: bool = False) -> TextGenerator:
    if use_llm:
        return OpenAITextGenerator()
    return LocalTemplateGenerator()
