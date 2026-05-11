from __future__ import annotations

import hashlib
import re

from ai_brief.models import Article


def dedupe_articles(articles: list[Article]) -> list[Article]:
    seen_urls: set[str] = set()
    seen_titles: set[str] = set()
    result: list[Article] = []
    for article in articles:
        canonical_url = article.url.split("#", 1)[0].rstrip("/")
        title_hash = normalized_title_hash(article.title)
        if canonical_url in seen_urls or title_hash in seen_titles:
            continue
        seen_urls.add(canonical_url)
        seen_titles.add(title_hash)
        result.append(article)
    return result


def normalized_title_hash(title: str) -> str:
    normalized = re.sub(r"\W+", " ", title.lower()).strip()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()

