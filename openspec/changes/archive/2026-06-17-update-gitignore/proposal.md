## Why

The `.gitignore` file is missing common entries that should always be ignored: the `implement/` directory, `.env` secrets, Python tool caches, and OS artifacts. Without these, generated files and secrets risk being accidentally committed.

## What Changes

- Add `implement/` to root `.gitignore` (requested)
- Add `.env` to root `.gitignore` (secrets already exist on disk)
- Add Python tool cache directories (`.pytest_cache/`, `.ruff_cache/`, `.mypy_cache/`)
- Add `.DS_Store` to root `.gitignore` (macOS artifacts)
- No changes to `.opencode/.gitignore` or `.venv/.gitignore`

## Capabilities

### New Capabilities

No new capabilities — this is a project-configuration change, not an API feature.

### Modified Capabilities

No existing specs are affected.

## Impact

- `.gitignore` — entries added only; no removals
- No code, API, or dependency changes
- No breaking changes
