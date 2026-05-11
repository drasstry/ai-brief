from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any

import httpx

from ai_brief.models import Article


def fetch_search_articles(config: dict[str, Any], topics: list[str]) -> list[Article]:
    search_config = config.get("sources", {}).get("search", {})
    if not search_config.get("enabled", False):
        return []
    if search_config.get("provider") != "serper":
        return []

    api_key = os.getenv(search_config.get("api_key_env", "SERPER_API_KEY"), "")
    if not api_key:
        return []

    articles: list[Article] = []
    num_results = int(search_config.get("num_results_per_topic", 10))
    headers = {"X-API-KEY": api_key, "Content-Type": "application/json"}
    with httpx.Client(timeout=20) as client:
        for topic in topics:
            response = client.post(
                "https://google.serper.dev/news",
                headers=headers,
                json={"q": topic, "num": num_results},
            )
            response.raise_for_status()
            for item in response.json().get("news", []):
                if not item.get("link") or not item.get("title"):
                    continue
                articles.append(
                    Article(
                        title=item["title"],
                        url=item["link"],
                        source=item.get("source", "Serper News"),
                        published_at=None,
                        fetched_at=datetime.now(timezone.utc),
                        content=item.get("snippet", ""),
                        topic_hits=[topic],
                    )
                )
    return articles


def is_search_enabled(config: dict[str, Any]) -> bool:
    return bool(config.get("sources", {}).get("search", {}).get("enabled", False))


def is_search_configured(config: dict[str, Any]) -> bool:
    search_config = config.get("sources", {}).get("search", {})
    if not search_config.get("enabled", False):
        return False
    if search_config.get("provider") != "serper":
        return False
    return bool(os.getenv(search_config.get("api_key_env", "SERPER_API_KEY"), ""))


def should_fallback_to_rss(config: dict[str, Any]) -> bool:
    search_config = config.get("sources", {}).get("search", {})
    return bool(search_config.get("fallback_to_rss", True))
