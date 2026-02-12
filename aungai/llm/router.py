from __future__ import annotations

from typing import Any

from ..agent.models import TaskType
from ..config import AppSettings
from .base import LLMClient
from .providers import ClaudeProvider, OllamaProvider, OpenAIProvider


class LLMRouter:
    def __init__(self, settings: AppSettings) -> None:
        self._clients: dict[str, LLMClient] = {}
        self._settings = settings
        self._build_clients()

    def _build_clients(self) -> None:
        if self._settings.openai_api_key:
            self._clients["openai"] = OpenAIProvider(
                api_key=self._settings.openai_api_key, model=self._settings.openai_model
            )
        if self._settings.anthropic_api_key:
            self._clients["claude"] = ClaudeProvider(
                api_key=self._settings.anthropic_api_key, model=self._settings.claude_model
            )
        self._clients["ollama"] = OllamaProvider(host=self._settings.ollama_host, model=self._settings.ollama_model)

    def select_model(self, task_type: TaskType, override: str | None = None) -> str:
        if override:
            return override
        if task_type == TaskType.SYSTEM:
            return "ollama"
        if task_type == TaskType.CODING:
            return "openai"
        if task_type == TaskType.REASONING:
            return "claude"
        return self._settings.default_model

    def generate(self, model_name: str, prompt: str, system: str | None = None) -> str:
        client = self._clients.get(model_name)
        if not client:
            # Fallback chain for resilience.
            for name in ("openai", "claude", "ollama"):
                if name in self._clients:
                    client = self._clients[name]
                    break
        if not client:
            raise RuntimeError("No LLM provider configured. Check .env keys.")
        return client.generate(prompt=prompt, system=system)

    @property
    def available_models(self) -> list[str]:
        return list(self._clients.keys())

    def health(self) -> dict[str, Any]:
        return {"available_models": self.available_models, "default_model": self._settings.default_model}

