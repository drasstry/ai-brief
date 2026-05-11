from __future__ import annotations

from typing import Protocol


class LLMProvider(Protocol):
    def generate(self, messages: list[dict[str, str]]) -> str:
        ...

