from __future__ import annotations

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any

import feedparser

from ai_brief.models import Article


def fetch_rss_articles(config: dict[str, Any]) -> list[Article]:
    articles: list[Article] = []
    for feed in rss_feeds(config):
        if not feed.get("enabled", True):
            continue
        parsed = feedparser.parse(feed["url"])
        source_name = feed.get("name") or parsed.feed.get("title") or feed["url"]
        for entry in parsed.entries:
            url = entry.get("link", "")
            title = entry.get("title", "").strip()
            if not url or not title:
                continue
            articles.append(
                Article(
                    title=title,
                    url=url,
                    source=source_name,
                    author=entry.get("author", ""),
                    published_at=parse_entry_date(entry),
                    fetched_at=datetime.now(timezone.utc),
                    content=extract_content(entry),
                )
            )
    return articles


def rss_feeds(config: dict[str, Any]) -> list[dict[str, Any]]:
    rss_config = config.get("sources", {}).get("rss", [])
    if isinstance(rss_config, list):
        return rss_config
    if isinstance(rss_config, dict):
        return rss_config.get("feeds", [])
    return []


def parse_entry_date(entry: dict[str, Any]) -> datetime | None:
    for key in ("published", "updated", "created"):
        value = entry.get(key)
        if not value:
            continue
        try:
            dt = parsedate_to_datetime(value)
            if dt.tzinfo is None:
                return dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(timezone.utc)
        except (TypeError, ValueError):
            continue
    return None


def extract_content(entry: dict[str, Any]) -> str:
    if entry.get("summary"):
        return strip_htmlish(entry["summary"])
    content = entry.get("content") or []
    if content and isinstance(content, list):
        return strip_htmlish(content[0].get("value", ""))
    return ""


def strip_htmlish(value: str) -> str:
    return " ".join(value.replace("\n", " ").replace("\t", " ").split())
