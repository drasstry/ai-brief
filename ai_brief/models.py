from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Article:
    title: str
    url: str
    source: str = ""
    author: str = ""
    published_at: datetime | None = None
    fetched_at: datetime | None = None
    content: str = ""
    summary: str = ""
    topic_hits: list[str] = field(default_factory=list)
    importance: int | None = None
    category: str = ""
    reason: str = ""

