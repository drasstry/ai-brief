from __future__ import annotations

from datetime import datetime, timedelta, timezone

from ai_brief.models import Article


def filter_by_lookback(articles: list[Article], lookback_hours: int) -> list[Article]:
    cutoff = datetime.now(timezone.utc) - timedelta(hours=lookback_hours)
    result: list[Article] = []
    for article in articles:
        if article.published_at is None or article.published_at >= cutoff:
            result.append(article)
    return result


def filter_by_topics(articles: list[Article], topics: list[str]) -> list[Article]:
    if not topics:
        return articles

    result: list[Article] = []
    lowered_topics = [(topic, topic.lower()) for topic in topics]
    for article in articles:
        text = f"{article.title}\n{article.content}".lower()
        hits = [original for original, lowered in lowered_topics if lowered in text]
        if hits:
            article.topic_hits = sorted(set(article.topic_hits + hits))
            result.append(article)
    return result

