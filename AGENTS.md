# AGENTS.md

## Dev commands

```bash
uv sync                          # install deps (includes debugpy dev dep)
uv run uvicorn main:app --reload # dev server (default :8000)
uv run python -m app             # debug entry point (no --reload; for use under a debugger)
```

No test suite, linter, or CI is configured. Do not assume `pytest`, `ruff`, or `mypy` will run.

## Debugging

The project supports editor-integrated debugging via `debugpy` (added as a dev dependency). Two VS Code configurations live in `.vscode/launch.json`.

**Launch mode (F5 → `FastAPI: Launch`):** VS Code starts the app under `debugpy` by running the `app` module (`python -m app`, no `--reload`) on `127.0.0.1:8000`. Set breakpoints in `main.py` or `app/**`, press F5, then send requests via `/docs`. Best for deterministic single-request debugging (e.g. `parse_expense`).

**Attach mode:** Run the app with a debug listener from a terminal, then F5 → `FastAPI: Attach`:

```bash
uv run python -m debugpy --listen 127.0.0.1:5678 --wait-for-client -m uvicorn main:app --reload
```

VS Code attaches to `127.0.0.1:5678` and breakpoints in `app/**` hit on the next matching request. Best when you want reload-on-save. Note: with `--reload`, the reloader spawns a child process that `debugpy` cannot always follow, so breakpoints may be missed right after a reload — re-attach if needed. The listener is bound to `127.0.0.1` only (no remote exposure).

**Host/port overrides:** Both modes honor `APP_HOST` and `APP_PORT` env vars (defaults `127.0.0.1` / `8000`). Override in the `Launch` config's `env` block or in the attach shell command.

**Note:** Launch mode does not support `--reload` (debugpy + the reloader child process conflict). Use attach mode if you need reload-on-save.

`.env` must exist with required vars before any debug session — `Settings()` is instantiated at module import, so missing vars crash before breakpoints are reached (visible in the Debug Console).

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
