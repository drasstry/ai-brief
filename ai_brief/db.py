from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .config import DEFAULT_DB_PATH
from .models import Article


def connect(db_path: Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path = DEFAULT_DB_PATH) -> None:
    with connect(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS articles (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              title TEXT NOT NULL,
              url TEXT NOT NULL UNIQUE,
              source TEXT,
              author TEXT,
              published_at TEXT,
              fetched_at TEXT NOT NULL,
              content TEXT,
              content_hash TEXT,
              topic_hits TEXT,
              importance INTEGER,
              category TEXT,
              reason TEXT,
              summary TEXT,
              sent_at TEXT
            );

            CREATE TABLE IF NOT EXISTS runs (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              started_at TEXT NOT NULL,
              finished_at TEXT,
              status TEXT,
              articles_fetched INTEGER DEFAULT 0,
              articles_selected INTEGER DEFAULT 0,
              message_sent INTEGER DEFAULT 0,
              error TEXT
            );

            CREATE TABLE IF NOT EXISTS sent_items (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              article_url TEXT NOT NULL UNIQUE,
              sent_at TEXT NOT NULL
            );
            """
        )


def known_urls(db_path: Path = DEFAULT_DB_PATH) -> set[str]:
    init_db(db_path)
    with connect(db_path) as conn:
        rows = conn.execute("SELECT article_url FROM sent_items").fetchall()
    return {row["article_url"] for row in rows}


def save_articles(articles: list[Article], db_path: Path = DEFAULT_DB_PATH) -> None:
    init_db(db_path)
    now = datetime.now(timezone.utc).isoformat()
    with connect(db_path) as conn:
        for article in articles:
            conn.execute(
                """
                INSERT OR IGNORE INTO articles (
                  title, url, source, author, published_at, fetched_at, content,
                  content_hash, topic_hits, importance, category, reason, summary
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    article.title,
                    article.url,
                    article.source,
                    article.author,
                    article.published_at.isoformat() if article.published_at else None,
                    article.fetched_at.isoformat() if article.fetched_at else now,
                    article.content,
                    "",
                    json.dumps(article.topic_hits, ensure_ascii=False),
                    article.importance,
                    article.category,
                    article.reason,
                    article.summary,
                ),
            )


def mark_sent(articles: list[Article], db_path: Path = DEFAULT_DB_PATH) -> None:
    init_db(db_path)
    now = datetime.now(timezone.utc).isoformat()
    with connect(db_path) as conn:
        for article in articles:
            conn.execute(
                "INSERT OR IGNORE INTO sent_items (article_url, sent_at) VALUES (?, ?)",
                (article.url, now),
            )
            conn.execute(
                "UPDATE articles SET sent_at = ? WHERE url = ?",
                (now, article.url),
            )

