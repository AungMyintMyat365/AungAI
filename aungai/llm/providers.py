from __future__ import annotations

from anthropic import Anthropic
from ollama import Client as OllamaClient
from openai import OpenAI

from .base import LLMClient


class OpenAIProvider(LLMClient):
    def __init__(self, api_key: str, model: str) -> None:
        self._client = OpenAI(api_key=api_key)
        self._model = model

    def generate(self, prompt: str, system: str | None = None) -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        resp = self._client.chat.completions.create(model=self._model, messages=messages)
        return resp.choices[0].message.content or ""


class ClaudeProvider(LLMClient):
    def __init__(self, api_key: str, model: str) -> None:
        self._client = Anthropic(api_key=api_key)
        self._model = model

    def generate(self, prompt: str, system: str | None = None) -> str:
        resp = self._client.messages.create(
            model=self._model,
            max_tokens=1024,
            system=system or "You are a precise systems assistant.",
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(block.text for block in resp.content if getattr(block, "text", None))


class OllamaProvider(LLMClient):
    def __init__(self, host: str, model: str) -> None:
        self._client = OllamaClient(host=host)
        self._model = model

    def generate(self, prompt: str, system: str | None = None) -> str:
        full_prompt = f"{system}\n\n{prompt}" if system else prompt
        resp = self._client.generate(model=self._model, prompt=full_prompt)
        return resp.get("response", "")

