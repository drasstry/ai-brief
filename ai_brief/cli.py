from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from . import db
from .config import DEFAULT_CONFIG_PATH, ensure_project_files, load_config, save_config
from .collectors.rss import rss_feeds
from .llm.factory import SUPPORTED_PROVIDERS, create_llm_provider
from .pipeline.runner import run_once
from .scheduler import start_scheduler
from .telegram import send_telegram_message

app = typer.Typer(help="AI news brief CLI.")
topic_app = typer.Typer(help="Manage topics.")
source_app = typer.Typer(help="Manage sources.")
model_app = typer.Typer(help="Manage model settings.")
telegram_app = typer.Typer(help="Manage Telegram settings.")
schedule_app = typer.Typer(help="Run scheduler.")

app.add_typer(topic_app, name="topic")
app.add_typer(source_app, name="source")
app.add_typer(model_app, name="model")
app.add_typer(telegram_app, name="telegram")
app.add_typer(schedule_app, name="schedule")

console = Console()


@app.command()
def init(config_path: Path = DEFAULT_CONFIG_PATH) -> None:
    """Create config, env example, env file, and SQLite database."""
    ensure_project_files(config_path)
    db.init_db()
    console.print("[green]AI Brief initialized.[/green]")
    console.print("Next: edit .env, then run `ai-brief preview`.")


@app.command()
def preview(no_ai: bool = typer.Option(False, help="Skip AI and use source summaries.")) -> None:
    """Generate a brief without sending it."""
    config = load_config()
    brief = run_once(config, send=False, use_ai=not no_ai)
    console.print(brief)


@app.command()
def run(no_ai: bool = typer.Option(False, help="Skip AI and use source summaries.")) -> None:
    """Generate and send a brief to Telegram."""
    config = load_config()
    brief = run_once(config, send=True, use_ai=not no_ai)
    console.print("[green]Brief sent to Telegram.[/green]")
    console.print(brief)


@topic_app.command("list")
def list_topics() -> None:
    config = load_config()
    table = Table("Topic", "Enabled")
    for item in config.get("topics", []):
        table.add_row(item.get("name", ""), str(item.get("enabled", True)))
    console.print(table)


@topic_app.command("add")
def add_topic(name: str) -> None:
    config = load_config()
    topics = config.setdefault("topics", [])
    if any(item.get("name", "").lower() == name.lower() for item in topics):
        console.print("[yellow]Topic already exists.[/yellow]")
        return
    topics.append({"name": name, "enabled": True})
    save_config(config)
    console.print(f"[green]Added topic:[/green] {name}")


@topic_app.command("remove")
def remove_topic(name: str) -> None:
    config = load_config()
    before = len(config.get("topics", []))
    config["topics"] = [
        item for item in config.get("topics", []) if item.get("name", "").lower() != name.lower()
    ]
    save_config(config)
    removed = before - len(config["topics"])
    console.print(f"[green]Removed {removed} topic(s).[/green]")


@source_app.command("list")
def list_sources() -> None:
    config = load_config()
    table = Table("Type", "Name", "URL", "Enabled")
    for item in rss_feeds(config):
        table.add_row("rss", item.get("name", ""), item.get("url", ""), str(item.get("enabled", True)))
    search = config.get("sources", {}).get("search", {})
    search_label = f"{search.get('provider', '')} ({search.get('api_key_env', '')})"
    table.add_row("search", search_label, "", str(search.get("enabled", False)))
    console.print(table)


@source_app.command("add-rss")
def add_rss(url: str, name: Optional[str] = typer.Option(None, "--name", "-n")) -> None:
    config = load_config()
    feeds = config.setdefault("sources", {}).setdefault("rss", [])
    if any(item.get("url") == url for item in feeds):
        console.print("[yellow]RSS source already exists.[/yellow]")
        return
    feeds.append({"name": name or url, "url": url, "enabled": True})
    save_config(config)
    console.print(f"[green]Added RSS source:[/green] {name or url}")


@source_app.command("disable")
def disable_source(name: str) -> None:
    config = load_config()
    changed = 0
    for item in config.get("sources", {}).get("rss", []):
        if item.get("name", "").lower() == name.lower():
            item["enabled"] = False
            changed += 1
    save_config(config)
    console.print(f"[green]Disabled {changed} source(s).[/green]")


@model_app.command("list")
def list_models() -> None:
    table = Table("Provider", "Adapter")
    for provider in SUPPORTED_PROVIDERS:
        adapter = provider if provider in {"anthropic", "gemini"} else "openai-compatible"
        table.add_row(provider, adapter)
    console.print(table)


@model_app.command("set")
def set_model(
    provider: str,
    model: Optional[str] = typer.Option(None, "--model"),
    base_url: Optional[str] = typer.Option(None, "--base-url"),
    api_key_env: Optional[str] = typer.Option(None, "--api-key-env"),
) -> None:
    config = load_config()
    config.setdefault("model", {})["provider"] = provider
    if model is not None:
        config["model"]["model"] = model
    if base_url is not None:
        config["model"]["base_url"] = base_url
    if api_key_env is not None:
        config["model"]["api_key_env"] = api_key_env
    save_config(config)
    console.print("[green]Model configuration updated.[/green]")


@model_app.command("test")
def test_model() -> None:
    config = load_config()
    provider = create_llm_provider(config)
    result = provider.generate(
        [
            {"role": "system", "content": "You are a concise assistant."},
            {"role": "user", "content": "Reply with: model ok"},
        ]
    )
    console.print(result)


@telegram_app.command("setup")
def telegram_setup(
    chat_id: str = typer.Option(..., "--chat-id"),
    bot_token_env: str = typer.Option("TELEGRAM_BOT_TOKEN", "--bot-token-env"),
) -> None:
    config = load_config()
    config.setdefault("telegram", {})["chat_id"] = chat_id
    config["telegram"]["bot_token_env"] = bot_token_env
    save_config(config)
    console.print("[green]Telegram configuration updated.[/green]")


@telegram_app.command("test")
def telegram_test() -> None:
    config = load_config()
    send_telegram_message(config, "AI Brief Telegram test message.")
    console.print("[green]Telegram test message sent.[/green]")


@schedule_app.command("start")
def schedule_start() -> None:
    config = load_config()
    start_scheduler(config)
