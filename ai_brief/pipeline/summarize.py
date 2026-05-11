from __future__ import annotations

import json
from typing import Any

from ai_brief.llm.factory import create_llm_provider
from ai_brief.models import Article


def generate_ai_brief(config: dict[str, Any], articles: list[Article]) -> str:
    provider = create_llm_provider(config)
    article_payload = [
        {
            "title": article.title,
            "source": article.source,
            "url": article.url,
            "published_at": article.published_at.isoformat() if article.published_at else "",
            "topic_hits": article.topic_hits,
            "content": article.content[:900],
        }
        for article in articles
    ]
    language = config.get("app", {}).get("language", "zh")
    max_items = config.get("brief", {}).get("max_items_in_brief", 10)
    messages = [
        {
            "role": "system",
            "content": (
                "You are a concise market intelligence analyst. "
                "Select the most important updates, remove duplicates, and write for Telegram."
            ),
        },
        {
            "role": "user",
            "content": build_prompt(article_payload, language, max_items),
        },
    ]
    return provider.generate(messages).strip()


def build_prompt(article_payload: list[dict[str, Any]], language: str, max_items: int) -> str:
    if language == "zh":
        return (
            "请根据下面的资讯生成一份中文 Telegram 早报。\n"
            f"最多保留 {max_items} 条。请按重要性排序，过滤重复和低价值内容。\n"
            "每条包含：标题、重要性(1-5星)、摘要、为什么重要、来源链接。\n"
            "最后给出 2-4 条趋势观察。不要编造信息。\n\n"
            f"{json.dumps(article_payload, ensure_ascii=False)}"
        )
    return (
        "Create an English Telegram brief from the following articles. "
        f"Keep at most {max_items} items, rank by importance, remove duplicates, "
        "and include title, importance, summary, why it matters, and source link. "
        "Finish with 2-4 trend observations. Do not invent facts.\n\n"
        f"{json.dumps(article_payload, ensure_ascii=False)}"
    )

