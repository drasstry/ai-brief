from __future__ import annotations

import os
from typing import Any

import httpx


class GeminiProvider:
    def __init__(self, model_config: dict[str, Any]):
        self.model_config = model_config
        self.api_key = os.getenv(model_config.get("api_key_env", "GEMINI_API_KEY"), "")
        self.base_url = model_config.get("base_url") or "https://generativelanguage.googleapis.com/v1beta"
        self.model = model_config.get("model", "")
        self.temperature = model_config.get("temperature", 0.2)
        self.max_tokens = model_config.get("max_tokens", 3000)

    @property
    def ready(self) -> bool:
        return bool(self.api_key and self.model)

    def generate(self, messages: list[dict[str, str]]) -> str:
        if not self.ready:
            raise RuntimeError("Gemini is not configured. Set model and GEMINI_API_KEY.")

        contents = []
        system_text = ""
        for message in messages:
            if message["role"] == "system":
                system_text += message["content"] + "\n\n"
                continue
            role = "model" if message["role"] == "assistant" else "user"
            contents.append({"role": role, "parts": [{"text": message["content"]}]})

        payload: dict[str, Any] = {
            "contents": contents,
            "generationConfig": {
                "temperature": self.temperature,
                "maxOutputTokens": self.max_tokens,
            },
        }
        if system_text:
            payload["systemInstruction"] = {"parts": [{"text": system_text.strip()}]}

        url = f"{self.base_url.rstrip('/')}/models/{self.model}:generateContent"
        with httpx.Client(timeout=90) as client:
            response = client.post(url, params={"key": self.api_key}, json=payload)
            response.raise_for_status()
        data = response.json()
        candidates = data.get("candidates", [])
        if not candidates:
            return ""
        parts = candidates[0].get("content", {}).get("parts", [])
        return "".join(part.get("text", "") for part in parts)

