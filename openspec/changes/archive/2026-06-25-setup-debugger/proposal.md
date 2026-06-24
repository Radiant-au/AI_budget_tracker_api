## Why

The project runs via `uv run uvicorn main:app --reload`, but there is no debugger configuration, so developers must rely on `print()` and logs to diagnose issues. A proper debugger setup lets developers set breakpoints, step through request handlers, inspect variables, and diagnose AI/DB failures directly in their editor—dramatically reducing debugging time for issues in `parse_expense` (AI JSON validation) and `query_expenses_by_month` (Supabase queries).

## What Changes

- Add a VS Code `launch.json` with a debug configuration that launches `uvicorn` under `debugpy` so the FastAPI app can be debugged from the editor.
- Add a debug configuration that attaches to an already-running `uvicorn --reload` process via `debugpy` for reload-aware debugging.
- Add a small `app/__main__.py` (or equivalent) entry point so the app can be launched with `python -m debugpy`/`python -m app` semantics that keep `--reload` compatible with breakpoints.
- Document the debug workflow in `AGENTS.md` (how to start debug, where to set breakpoints).
- **BREAKING**: none. Dev-only tooling; production behavior unchanged.

## Capabilities

### New Capabilities
- `dev-debugging`: Editor-integrated debugging for the FastAPI app, supporting launch-with-breakpoints and attach-to-reload modes.

### Modified Capabilities
<!-- None. The expenses-api behavior and contracts are unchanged. -->

## Impact

- **New files**: `.vscode/launch.json`, `app/__main__.py` (debug entry point).
- **Edited files**: `AGENTS.md` (debug commands section), `pyproject.toml` (add `debugpy` dev dependency).
- **Dependencies**: adds `debugpy` as a dev dependency.
- **No runtime/API changes**: the `expenses` endpoints, Pydantic models, AI client, and Supabase layer are untouched. AI JSON output continues to be validated with Pydantic models (`ExpenseParsed`).
