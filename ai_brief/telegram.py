from __future__ import annotations

import os
from typing import Any

import httpx

from ai_brief.pipeline.formatter import split_telegram_message


def send_telegram_message(config: dict[str, Any], message: str) -> None:
    telegram_config = config.get("telegram", {})
    token = os.getenv(telegram_config.get("bot_token_env", "TELEGRAM_BOT_TOKEN"), "")
    chat_id = str(telegram_config.get("chat_id", "")).strip()
    if not token:
        raise RuntimeError("Telegram bot token is missing. Set TELEGRAM_BOT_TOKEN in .env.")
    if not chat_id:
        raise RuntimeError("Telegram chat_id is missing. Run telegram setup or edit config.yaml.")

    with httpx.Client(timeout=30) as client:
        for chunk in split_telegram_message(message):
            response = client.post(
                f"https://api.telegram.org/bot{token}/sendMessage",
                json={
                    "chat_id": chat_id,
                    "text": chunk,
                    "disable_web_page_preview": True,
                },
            )
            response.raise_for_status()

