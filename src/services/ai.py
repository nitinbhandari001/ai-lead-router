"""Multi-provider AI service (Groq → Gemini → OpenRouter → None)."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
import structlog
from openai import OpenAI
from src.config import Settings

log = structlog.get_logger(__name__)


@dataclass
class LLMProvider:
    name: str
    client: OpenAI
    model: str


class AIService:
    def __init__(self, providers: list[LLMProvider]) -> None:
        self._providers = providers

    @classmethod
    def from_settings(cls, settings: Settings) -> "AIService":
        providers: list[LLMProvider] = []
        if settings.groq_api_key:
            providers.append(LLMProvider(
                name="groq",
                client=OpenAI(api_key=settings.groq_api_key, base_url="https://api.groq.com/openai/v1"),
                model="llama-3.1-8b-instant",
            ))
        if settings.gemini_api_key:
            providers.append(LLMProvider(
                name="gemini",
                client=OpenAI(api_key=settings.gemini_api_key, base_url="https://generativelanguage.googleapis.com/v1beta/openai/"),
                model="gemini-2.0-flash",
            ))
        if settings.openrouter_api_key:
            providers.append(LLMProvider(
                name="openrouter",
                client=OpenAI(api_key=settings.openrouter_api_key, base_url="https://openrouter.ai/api/v1"),
                model="meta-llama/llama-3.1-8b-instruct:free",
            ))
        log.info("ai_providers_configured", count=len(providers))
        return cls(providers)

    def call_llm(self, system: str, user: str) -> Optional[str]:
        for provider in self._providers:
            try:
                resp = provider.client.chat.completions.create(
                    model=provider.model,
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                    max_tokens=512,
                    temperature=0.3,
                )
                text = resp.choices[0].message.content
                log.info("llm_success", provider=provider.name)
                return text
            except Exception as exc:
                log.warning("llm_failed", provider=provider.name, error=str(exc))
        return None
