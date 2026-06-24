## Purpose

The dev-debugging capability provides editor-integrated debugging for the FastAPI backend, letting developers start the app under `debugpy` (launch mode) or attach a debugger to a running reload server (attach mode). It covers the VS Code launch configurations, the `python -m app` debug entry point, the `debugpy` dev dependency, and the workflow documentation in `AGENTS.md`.

## Requirements

### Requirement: Launch debug configuration
The system SHALL provide a VS Code launch configuration named `FastAPI: Launch` that starts the FastAPI app under `debugpy` with the app listening on `127.0.0.1:8000`, and SHALL support editor breakpoints in `main.py` and `app/**`.

#### Scenario: Developer starts a debug session
- **WHEN** the developer selects `FastAPI: Launch` and presses F5 (or Run > Start Debugging)
- **THEN** VS Code starts the app under `debugpy` on `127.0.0.1:8000` and breakpoints set in `app/routers/expenses.py` are hit when a request is processed

#### Scenario: Import-time config error
- **WHEN** `.env` is missing required variables and the developer starts `FastAPI: Launch`
- **THEN** the debug session terminates with the `pydantic-settings` validation error visible in the Debug Console

### Requirement: Attach debug configuration
The system SHALL provide a VS Code launch configuration named `FastAPI: Attach` that attaches `debugpy` to a running uvicorn process listening for debug clients on `127.0.0.1:5678`.

#### Scenario: Developer attaches to a running reload server
- **WHEN** the developer runs the documented `uvicorn ... --reload` command with the debug listener enabled, selects `FastAPI: Attach`, and presses F5
- **THEN** VS Code attaches to the running process and breakpoints set in `app/**` are hit on the next matching request

#### Scenario: No listener running
- **WHEN** the developer starts `FastAPI: Attach` while no process is listening on `127.0.0.1:5678`
- **THEN** VS Code reports a connection failure in the Debug Console without crashing the editor

### Requirement: Debug entry point module
The system SHALL provide an `app/__main__.py` module that launches `uvicorn` with the `main:app` ASGI app, bound to `127.0.0.1:8000`, without the `--reload` flag, so the app can be executed as `python -m app` under a debugger.

#### Scenario: Run app as a module
- **WHEN** the developer runs `python -m app` (or debugpy launches it)
- **THEN** uvicorn serves the FastAPI app on `127.0.0.1:8000` and the process stays in the foreground until interrupted

#### Scenario: Host and port override via environment
- **WHEN** the developer sets `APP_HOST` and `APP_PORT` environment variables and runs `python -m app`
- **THEN** uvicorn binds to the specified host and port instead of the `127.0.0.1:8000` defaults

### Requirement: debugpy dev dependency
The project SHALL declare `debugpy` as a development-only dependency, excluded from production installs, and `uv sync` SHALL install it into the dev environment.

#### Scenario: Fresh dev environment setup
- **WHEN** a developer runs `uv sync` on a clean checkout
- **THEN** `debugpy` is installed into `.venv` and importable by the VS Code Python extension

#### Scenario: Production dependency cleanliness
- **WHEN** production dependencies are resolved (e.g. `uv sync --no-dev`)
- **THEN** `debugpy` is NOT included in the resolved set

### Requirement: Debug workflow documentation
`AGENTS.md` SHALL document how to start the app under the debugger (launch mode), how to attach to a running reload server (attach mode), and the note that launch mode does not support `--reload`.

#### Scenario: Developer reads AGENTS.md to debug
- **WHEN** a developer opens `AGENTS.md` looking for how to debug
- **THEN** they find a "Debugging" section with the launch and attach commands and the reload trade-off