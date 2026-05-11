from __future__ import annotations

import os
from typing import Any

import httpx


class AnthropicProvider:
    def __init__(self, model_config: dict[str, Any]):
        self.model_config = model_config
        self.api_key = os.getenv(model_config.get("api_key_env", "ANTHROPIC_API_KEY"), "")
        self.base_url = model_config.get("base_url") or "https://api.anthropic.com/v1"
        self.model = model_config.get("model", "")
        self.temperature = model_config.get("temperature", 0.2)
        self.max_tokens = model_config.get("max_tokens", 3000)

    @property
    def ready(self) -> bool:
        return bool(self.api_key and self.model)

    def generate(self, messages: list[dict[str, str]]) -> str:
        if not self.ready:
            raise RuntimeError("Anthropic is not configured. Set model and ANTHROPIC_API_KEY.")

        system_parts = [m["content"] for m in messages if m["role"] == "system"]
        chat_messages = [m for m in messages if m["role"] != "system"]
        payload = {
            "model": self.model,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "messages": chat_messages,
        }
        if system_parts:
            payload["system"] = "\n\n".join(system_parts)

        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }
        with httpx.Client(timeout=90) as client:
            response = client.post(f"{self.base_url.rstrip('/')}/messages", headers=headers, json=payload)
            response.raise_for_status()
        data = response.json()
        return "".join(part.get("text", "") for part in data.get("content", []))

