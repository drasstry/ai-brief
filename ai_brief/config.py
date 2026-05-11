from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv


DEFAULT_CONFIG_PATH = Path("config.yaml")
DEFAULT_DB_PATH = Path("data/ai_brief.sqlite")

DEFAULT_CONFIG: dict[str, Any] = {
    "app": {
        "timezone": "Asia/Shanghai",
        "language": "zh",
        "send_time": "08:00",
    },
    "topics": [
        {"name": "AI", "enabled": True},
        {"name": "OpenAI", "enabled": True},
        {"name": "AI Agent", "enabled": True},
        {"name": "large language model", "enabled": True},
    ],
    "sources": {
        "rss": [
            {
                "name": "OpenAI News",
                "url": "https://openai.com/news/rss.xml",
                "enabled": True,
            },
            {
                "name": "Google AI",
                "url": "https://blog.google/technology/ai/rss/",
                "enabled": True,
            },
            {
                "name": "Google DeepMind",
                "url": "https://blog.google/technology/google-deepmind/rss/",
                "enabled": True,
            },
            {
                "name": "Meta Newsroom",
                "url": "https://about.fb.com/news/feed/",
                "enabled": True,
            },
            {
                "name": "Meta Engineering",
                "url": "https://engineering.fb.com/feed/",
                "enabled": True,
            },
            {
                "name": "Hugging Face Blog",
                "url": "https://huggingface.co/blog/feed.xml",
                "enabled": True,
            },
            {
                "name": "Microsoft Research",
                "url": "https://www.microsoft.com/en-us/research/feed/",
                "enabled": True,
            },
            {
                "name": "NVIDIA Blog",
                "url": "https://blogs.nvidia.com/feed/",
                "enabled": True,
            },
        ],
        "search": {
            "enabled": True,
            "provider": "serper",
            "api_key_env": "SERPER_API_KEY",
            "num_results_per_topic": 10,
            "fallback_to_rss": True,
        },
    },
    "telegram": {
        "bot_token_env": "TELEGRAM_BOT_TOKEN",
        "chat_id": "",
    },
    "model": {
        "provider": "doubao",
        "model": "",
        "api_key_env": "DOUBAO_API_KEY",
        "base_url": "",
        "temperature": 0.2,
        "max_tokens": 3000,
    },
    "brief": {
        "lookback_hours": 24,
        "max_articles_before_ai": 40,
        "max_items_in_brief": 10,
        "min_importance": 3,
        "enable_dedupe": True,
    },
}


def load_config(path: Path = DEFAULT_CONFIG_PATH) -> dict[str, Any]:
    load_dotenv()
    if not path.exists():
        return deepcopy(DEFAULT_CONFIG)
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    return merge_dicts(deepcopy(DEFAULT_CONFIG), data)


def save_config(config: dict[str, Any], path: Path = DEFAULT_CONFIG_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        yaml.safe_dump(config, f, allow_unicode=True, sort_keys=False)


def ensure_project_files(config_path: Path = DEFAULT_CONFIG_PATH) -> None:
    if not config_path.exists():
        save_config(deepcopy(DEFAULT_CONFIG), config_path)

    env_example = Path(".env.example")
    if not env_example.exists():
        env_example.write_text(
            "\n".join(
                [
                    "TELEGRAM_BOT_TOKEN=",
                    "DOUBAO_API_KEY=",
                    "OPENAI_API_KEY=",
                    "DEEPSEEK_API_KEY=",
                    "QWEN_API_KEY=",
                    "KIMI_API_KEY=",
                    "ZHIPU_API_KEY=",
                    "ANTHROPIC_API_KEY=",
                    "GEMINI_API_KEY=",
                    "SERPER_API_KEY=",
                    "",
                ]
            ),
            encoding="utf-8",
        )

    env_file = Path(".env")
    if not env_file.exists():
        env_file.write_text(env_example.read_text(encoding="utf-8"), encoding="utf-8")


def enabled_topics(config: dict[str, Any]) -> list[str]:
    return [
        item["name"]
        for item in config.get("topics", [])
        if item.get("enabled", True) and item.get("name")
    ]


def merge_dicts(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            merge_dicts(base[key], value)
        else:
            base[key] = value
    return base
