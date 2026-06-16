## Context

The project has three `.gitignore` files (root, `.opencode/`, `.venv/`). Only the root one needs changes. The `.env` file with secrets already exists on disk but is not ignored. The `implement/` directory exists and was explicitly requested to be ignored. Python tool caches (`.pytest_cache/`, `.ruff_cache/`, `.mypy_cache/`) are standard exclusions.

## Goals / Non-Goals

**Goals:**
- Ignore `implement/`, `.env`, tool caches, and `.DS_Store` in the root `.gitignore`
- Keep changes minimal — only touch the root `.gitignore`

**Non-Goals:**
- No changes to `.opencode/.gitignore` or `.venv/.gitignore`
- No code, API, or dependency modifications

## Decisions

- **Append vs inline**: Append new entries at the end of the existing file. No existing entries need modification.
- **Grouping**: Add entries in logical groups (project-specific, tool caches, OS) with section comments for clarity.
- **`.env` included**: The file already exists on disk and contains real secrets. It must be ignored. The `.env.example` serves as the tracked template instead.

## Risks / Trade-offs

- If `.env` is already tracked by git (unlikely — `git status` shows `Untracked`), adding it to `.gitignore` won't stop tracking. Must `git rm --cached` it first. Verify with `git status` before committing.
- Low risk — this is additive only; no existing exclusions are removed.
