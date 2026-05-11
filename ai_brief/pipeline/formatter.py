from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from ai_brief.models import Article


def format_fallback_brief(articles: list[Article], timezone_name: str, max_items: int) -> str:
    tz = ZoneInfo(timezone_name)
    date_text = datetime.now(tz).strftime("%Y-%m-%d")
    selected = articles[:max_items]
    if not selected:
        return f"AI Brief | {date_text}\n\nNo matching updates found in this run."

    lines = [f"AI Brief | {date_text}", "", "Today's Updates", ""]
    for index, article in enumerate(selected, start=1):
        summary = article.summary or article.content or "No short summary available."
        summary = compact(summary, 220)
        lines.extend(
            [
                f"{index}. {article.title}",
                f"Source: {article.source}",
                f"Summary: {summary}",
                f"Link: {article.url}",
                "",
            ]
        )
    return "\n".join(lines).strip()


def compact(text: str, limit: int) -> str:
    clean = " ".join(text.split())
    if len(clean) <= limit:
        return clean
    return clean[: limit - 3].rstrip() + "..."


def split_telegram_message(message: str, limit: int = 3900) -> list[str]:
    if len(message) <= limit:
        return [message]
    chunks: list[str] = []
    current: list[str] = []
    current_len = 0
    for paragraph in message.split("\n\n"):
        paragraph_len = len(paragraph) + 2
        if current and current_len + paragraph_len > limit:
            chunks.append("\n\n".join(current))
            current = []
            current_len = 0
        current.append(paragraph)
        current_len += paragraph_len
    if current:
        chunks.append("\n\n".join(current))
    return chunks

