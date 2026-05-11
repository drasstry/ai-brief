from __future__ import annotations

from typing import Any

from .anthropic import AnthropicProvider
from .gemini import GeminiProvider
from .openai_compatible import OpenAICompatibleProvider


OPENAI_COMPATIBLE_PROVIDERS = {
    "doubao",
    "openai",
    "deepseek",
    "qwen",
    "kimi",
    "zhipu",
    "openai-compatible",
}

SUPPORTED_PROVIDERS = sorted(
    OPENAI_COMPATIBLE_PROVIDERS | {"anthropic", "gemini"}
)


def create_llm_provider(config: dict[str, Any]) -> Any:
    provider = config.get("model", {}).get("provider", "doubao")
    if provider in OPENAI_COMPATIBLE_PROVIDERS:
        return OpenAICompatibleProvider(config["model"])
    if provider == "anthropic":
        return AnthropicProvider(config["model"])
    if provider == "gemini":
        return GeminiProvider(config["model"])
    raise ValueError(f"Unsupported provider: {provider}")
