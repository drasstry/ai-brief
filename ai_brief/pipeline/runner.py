from __future__ import annotations

from typing import Any

from rich.console import Console

from ai_brief import db
from ai_brief.collectors.rss import fetch_rss_articles
from ai_brief.collectors.search import (
    fetch_search_articles,
    is_search_configured,
    is_search_enabled,
    should_fallback_to_rss,
)
from ai_brief.config import DEFAULT_DB_PATH, enabled_topics
from ai_brief.llm.factory import create_llm_provider
from ai_brief.models import Article
from ai_brief.pipeline.dedupe import dedupe_articles
from ai_brief.pipeline.filtering import filter_by_lookback, filter_by_topics
from ai_brief.pipeline.formatter import format_fallback_brief
from ai_brief.pipeline.summarize import generate_ai_brief
from ai_brief.telegram import send_telegram_message

console = Console()


def build_brief(config: dict[str, Any], use_ai: bool = True) -> tuple[str, list[Article]]:
    topics = enabled_topics(config)
    articles = collect_articles(config, topics)

    lookback_hours = int(config.get("brief", {}).get("lookback_hours", 24))
    articles = filter_by_lookback(articles, lookback_hours)
    articles = filter_by_topics(articles, topics)

    if config.get("brief", {}).get("enable_dedupe", True):
        articles = dedupe_articles(articles)

    already_sent = db.known_urls(DEFAULT_DB_PATH)
    articles = [article for article in articles if article.url not in already_sent]

    max_before_ai = int(config.get("brief", {}).get("max_articles_before_ai", 40))
    articles = articles[:max_before_ai]
    db.save_articles(articles, DEFAULT_DB_PATH)

    max_items = int(config.get("brief", {}).get("max_items_in_brief", 10))
    timezone_name = config.get("app", {}).get("timezone", "Asia/Shanghai")

    if use_ai and articles:
        try:
            provider = create_llm_provider(config)
            if getattr(provider, "ready", False):
                return generate_ai_brief(config, articles), articles[:max_items]
        except Exception as exc:
            console.print(f"[yellow]AI summary skipped: {exc}[/yellow]")

    return format_fallback_brief(articles, timezone_name, max_items), articles[:max_items]


def collect_articles(config: dict[str, Any], topics: list[str]) -> list[Article]:
    if is_search_enabled(config):
        if is_search_configured(config):
            search_articles = fetch_search_articles(config, topics)
            if search_articles:
                return search_articles
            console.print("[yellow]Search returned no articles; using RSS fallback.[/yellow]")
        else:
            console.print("[yellow]Search API key is missing; using RSS fallback.[/yellow]")

    if should_fallback_to_rss(config):
        return fetch_rss_articles(config)

    return []


def run_once(config: dict[str, Any], send: bool = True, use_ai: bool = True) -> str:
    brief, selected_articles = build_brief(config, use_ai=use_ai)
    if send:
        send_telegram_message(config, brief)
        db.mark_sent(selected_articles, DEFAULT_DB_PATH)
    return brief
