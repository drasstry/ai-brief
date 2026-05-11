from __future__ import annotations

from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

from apscheduler.schedulers.blocking import BlockingScheduler
from rich.console import Console

from ai_brief.pipeline.runner import run_once

console = Console()


def start_scheduler(config: dict[str, Any]) -> None:
    timezone_name = config.get("app", {}).get("timezone", "Asia/Shanghai")
    send_time = config.get("app", {}).get("send_time", "08:00")
    hour_text, minute_text = send_time.split(":", 1)
    scheduler = BlockingScheduler(timezone=ZoneInfo(timezone_name))

    def job() -> None:
        console.print(f"[cyan]Running daily brief at {datetime.now().isoformat()}[/cyan]")
        try:
            run_once(config, send=True, use_ai=True)
            console.print("[green]Daily brief sent.[/green]")
        except Exception as exc:
            console.print(f"[red]Daily brief failed: {exc}[/red]")

    scheduler.add_job(job, "cron", hour=int(hour_text), minute=int(minute_text))
    console.print(
        f"[green]Scheduler started. Daily send time: {send_time} {timezone_name}[/green]"
    )
    scheduler.start()

