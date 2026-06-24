## Context

The backend is a FastAPI app launched via `uv run uvicorn main:app --reload`. The repo has no editor debugger config. Developers currently debug with `print()` and logs. The app loads config at import time via `pydantic-settings` (`app/config.py`), and AI JSON output is validated through Pydantic (`ExpenseParsed`) — both areas benefit from breakpoint inspection. The dev environment uses `uv` for dependency management and `.venv` for the interpreter. Editor of record for this project is VS Code (`.vscode/` is the conventional config location).

## Goals / Non-Goals

**Goals:**
- Provide a one-click VS Code debug launch that starts the FastAPI app under `debugpy` with breakpoints working in `app/` and `main.py`.
- Provide an attach mode so developers can keep `uvicorn --reload` running and attach the debugger to the reloaded process (useful when iterating on AI/DB code).
- Keep `--reload` working in both modes (or document the trade-off clearly).
- Add `debugpy` as a dev-only dependency via `uv`.
- Document the debug workflow in `AGENTS.md`.

**Non-Goals:**
- No production observability/tracing (e.g. OpenTelemetry) — this is local dev debugging only.
- No test-runner debugging (there is no test suite).
- No Docker/container debugging configuration.
- No changes to API behavior, models, AI client, or Supabase layer.

## Decisions

### Decision 1: Use `debugpy` + VS Code `launch.json` as the debug stack
**Rationale:** `debugpy` is the standard Python debugger backing VS Code's Python extension. It is lightweight, well-maintained, and works with FastAPI/uvicorn. Alternatives considered:
- `pdb`/`ipdb` in-terminal — no breakpoints in editor, poor UX for stepping through async handlers.
- `web-pdb` — remote terminal debugger, unnecessary for local dev.
- PyCharm run configs — project standardizes on VS Code (`.vscode/`).

### Decision 2: Two launch configurations — "FastAPI: Launch" and "FastAPI: Attach"
**Rationale:** Two distinct workflows matter here:
- **Launch**: VS Code starts `uvicorn` via `python -m debugpy` with `--reload` disabled (debugpy + reloader child processes conflict). Best for deterministic breakpoint debugging of a single request path (e.g. `parse_expense`).
- **Attach**: Developer runs `uv run uvicorn main:app --reload` with `--wait-for-client` semantics disabled, and the editor attaches to a `debugpy` listener. Best for iterative dev where reload-on-save is desired.

Alternatives considered:
- Single launch config with `--reload` — debugpy cannot reliably attach to the reloader's child process; breakpoints in `app/routers/expenses.py` are often missed. Rejected.

### Decision 3: Entry point via `app/__main__.py` that runs `uvicorn.run(...)`
**Rationale:** Launching `python -m app` under debugpy gives a single-process execution model where breakpoints in `app/` are hit reliably. The module calls `uvicorn.run("main:app", host, port, reload=False)` so the app factory string is reused. This avoids spawning a separate reloader subprocess (which debugpy cannot follow). Alternatives:
- Launch `uvicorn` as a module with `--reload` under debugpy — child-process breakpoint issue above.
- Use `fastapi` CLI (`fastapi dev`) — newer, but adds another tool and still has the reload/debugpy conflict.

### Decision 4: `debugpy` added as a dev dependency in `pyproject.toml` under `[tool.uv] dev-dependencies` (or `dependency-groups`)
**Rationale:** Keeps `debugpy` out of production installs; `uv sync` still pulls it for dev by default. Alternative: document manual `uv pip install debugpy` — not reproducible, drifts across machines.

### Decision 5: Bind debugger to `127.0.0.1` only
**Rationale:** Attach mode opens a `debugpy` listening socket; binding to localhost prevents accidental remote exposure. Documented in `AGENTS.md`.

## Risks / Trade-offs

- **[Reload vs. breakpoints conflict]** `--reload` spawns a child process that debugpy cannot follow → breakpoints missed. **Mitigation:** Launch mode runs without `--reload`; Attach mode documents that breakpoints only hit after attach and that reloads may require re-attach.
- **[Port collision on 8000]** Both launch and attach modes target port 8000 → if a dev server is already running, launch fails. **Mitigation:** Document stopping the running server first; configurable port in `launch.json`.
- **[Config crashes at import]** `Settings()` instantiates at module import; missing `.env` will crash before breakpoints in `app/config.py` are reached. **Mitigation:** Document that `.env` must exist; this is pre-existing behavior, not introduced by this change.
- **[Editor lock-in to VS Code]** `.vscode/launch.json` is VS Code-specific. **Mitigation:** Keep the `app/__main__.py` entry point editor-agnostic so other editors can attach to the same `debugpy` socket.
