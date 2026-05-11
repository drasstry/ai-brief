# Architecture

AI Brief is organized around a small pipeline:

```text
config -> search-first collection -> RSS fallback -> filtering -> dedupe -> LLM summary -> Telegram delivery -> sent history
```

## Modules

- `ai_brief/cli.py`: Typer command-line interface.
- `ai_brief/config.py`: default configuration, config loading, and project initialization.
- `ai_brief/db.py`: SQLite tables for articles, run history, and sent URLs.
- `ai_brief/collectors/`: Serper search and RSS collectors.
- `ai_brief/pipeline/`: filtering, dedupe, formatting, summarization, and run orchestration.
- `ai_brief/llm/`: provider adapters for OpenAI-compatible APIs, Anthropic, and Gemini.
- `ai_brief/telegram.py`: Telegram Bot API delivery.
- `ai_brief/scheduler.py`: foreground daily scheduler.

## Model Strategy

The core product code only calls `provider.generate(messages)`.

Most commercial APIs can be configured through the OpenAI-compatible adapter by changing:

- `model.provider`
- `model.model`
- `model.base_url`
- `model.api_key_env`

Anthropic and Gemini have dedicated adapters because their native APIs differ from Chat Completions.

## Local State

Local runtime files are intentionally ignored by Git:

- `.env`
- `config.yaml`
- `data/`
- `.venv/`

Use `config.example.yaml` and `.env.example` as public templates.

## Collection Strategy

AI Brief is search-first:

1. If `sources.search.enabled` is true and `SERPER_API_KEY` is available, it queries Serper News once per enabled topic.
2. If search is disabled, not configured, or returns no articles, it uses RSS fallback when `sources.search.fallback_to_rss` is true.
3. The default RSS feeds are curated official or authoritative sources so the project can still work without a paid search API.
