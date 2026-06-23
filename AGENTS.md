# AGENTS.md

## Dev commands

```bash
uv sync                          # install deps
uv run uvicorn main:app --reload # dev server (default :8000)
```

No test suite, linter, or CI is configured. Do not assume `pytest`, `ruff`, or `mypy` will run.

## Environment

Copy `.env.example` to `.env` before running. Required vars: `SUPABASE_URL`, `SUPABASE_KEY`, `AI_API_KEY`. Optional: `AI_MODEL` (default `gpt-4o`), `CORS_ORIGIN` (default `*`).

Config is loaded via `pydantic-settings` from `.env` at import time (`app/config.py`). `Settings()` is instantiated at module level, so missing env vars crash on import.

## Architecture

- **Entry point**: `main.py` — FastAPI app with CORS middleware, mounts routers from `app/routers/`.
- **`app/routers/expenses.py`** — two endpoints: `POST /expenses/parse` (text/image → AI → DB) and `GET /expenses/summary` (monthly AI summary).
- **`app/ai_client.py`** — `AIClient` ABC with `OpenAIClient` impl. Uses `response_format={"type": "json_object"}` and validates output through Pydantic `ExpenseParsed` model. Always validate AI JSON output with Pydantic models (project rule).
- **`app/database.py`** — thin Supabase client wrapper; singleton client, direct table operations on `expenses` table.
- **`app/models.py`** — all Pydantic schemas (input, parsed, output, summary, error).

## Workflow

This project uses **OpenSpec** for planning changes. Use the `openspec-propose` skill to create change proposals and `openspec-apply-change` to implement tasks. Specs live in `openspec/specs/`, changes in `openspec/changes/`.
