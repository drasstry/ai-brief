from __future__ import annotations

import os
from typing import Any

import httpx


class OpenAICompatibleProvider:
    def __init__(self, model_config: dict[str, Any]):
        self.model_config = model_config
        self.api_key = os.getenv(model_config.get("api_key_env", ""), "")
        self.base_url = model_config.get("base_url", "").rstrip("/")
        self.model = model_config.get("model", "")
        self.temperature = model_config.get("temperature", 0.2)
        self.max_tokens = model_config.get("max_tokens", 3000)

    @property
    def ready(self) -> bool:
        return bool(self.api_key and self.base_url and self.model)

    def generate(self, messages: list[dict[str, str]]) -> str:
        if not self.ready:
            raise RuntimeError(
                "Model is not configured. Set api key env, base_url, and model in config.yaml."
            )
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        url = f"{self.base_url}/chat/completions"
        with httpx.Client(timeout=90) as client:
            response = client.post(url, headers=headers, json=payload)
            response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]

