## 1. Dependencies

- [x] 1.1 Add `debugpy` as a dev dependency: run `uv add --dev debugpy` (or edit `pyproject.toml` to add a `[tool.uv] dev-dependencies` / `[dependency-groups] dev` section with `debugpy>=1.8.0`)
- [x] 1.2 Run `uv sync` and verify `uv run python -c "import debugpy; print(debugpy.__version__)"` prints a version
- [x] 1.3 Verify `uv sync --no-dev` does NOT install `debugpy`

## 2. Debug entry point

- [x] 2.1 Create `app/__main__.py` that imports `uvicorn` and calls `uvicorn.run("main:app", host=os.getenv("APP_HOST", "127.0.0.1"), port=int(os.getenv("APP_PORT", "8000")), reload=False)`
- [x] 2.2 Verify `uv run python -m app` starts the server on `127.0.0.1:8000` and serves `/docs`
- [x] 2.3 Verify `APP_HOST=0.0.0.0 APP_PORT=9000 uv run python -m app` binds to the overridden host/port

## 3. VS Code launch configurations

- [x] 3.1 Create `.vscode/launch.json` with a `FastAPI: Launch` config: `"module": "app"`, interpreter from `.venv`, `justMyCode: true`, env defaults, and a `FastAPI: Attach` config pointing at `127.0.0.1:5678`
- [x] 3.2 Ensure the launch config uses the project `.venv/bin/python` (or `${command:python.interpreterPath}`) so `uv`-installed packages resolve
- [ ] 3.3 Verify F5 on `FastAPI: Launch` starts the app and a breakpoint in `app/routers/expenses.py` (e.g. line in `parse_expense`) is hit by sending a request via `/docs`

## 4. Attach mode setup

- [x] 4.1 Document the attach-mode command in `AGENTS.md`: `uv run python -m debugpy --listen 127.0.0.1:5678 --wait-for-client -m uvicorn main:app --reload` (or equivalent `app/__main__` invocation), noting the reload/breakpoint trade-off
- [ ] 4.2 Verify the attach listener starts on `127.0.0.1:5678` and VS Code `FastAPI: Attach` connects and hits a breakpoint after a request

## 5. Documentation

- [x] 5.1 Add a `## Debugging` section to `AGENTS.md` covering launch mode (F5), attach mode (the `debugpy --listen` command + F5 attach), the `APP_HOST`/`APP_PORT` overrides, and the note that launch mode does not support `--reload`
- [x] 5.2 Update the existing `## Dev commands` block in `AGENTS.md` to mention `python -m app` as the debug entry point
- [x] 5.3 Add `.vscode/` to git only for `launch.json` (no secrets); ensure `.env` is already gitignored and no env values are committed

## 6. Verification

- [ ] 6.1 Launch mode: set a breakpoint in `app/ai_client.py:parse_expense` (after the `ExpenseParsed.model_validate_json(raw)` call), F5, send `POST /expenses/parse` from `/docs`, confirm breakpoint hits and locals are inspectable
- [x] 6.2 Launch mode: confirm that with a missing required env var the debug session fails fast in the Debug Console with the `pydantic-settings` error
- [ ] 6.3 Attach mode: run the documented attach command, F5 `FastAPI: Attach`, send a request, confirm a breakpoint in `app/database.py:query_expenses_by_month` is hit
- [x] 6.4 Confirm `uv run uvicorn main:app --reload` (the documented non-debug dev command) still works unchanged
