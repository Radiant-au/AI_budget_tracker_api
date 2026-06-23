## 1. Configuration

- [x] 1.1 Add `DASHSCOPE_API_KEY`, `DASHSCOPE_BASE_URL`, `QWEN_VISION_MODEL`, and `QWEN_TEXT_MODEL` to `.env.example` with defaults
- [x] 1.2 Add the same four fields to `Settings` in `app/config.py` with defaults `qwen2.5-vl-72b-instruct` and `qwen3-max` for the model fields
- [x] 1.3 Remove or repurpose `ai_api_key` and `ai_model` from `Settings` (confirm no other consumers first)

## 2. AI client refactor

- [x] 2.1 Rename `OpenAIClient` to `DashScopeClient` in `app/ai_client.py` and update `get_ai_client()` factory
- [x] 2.2 Update the `__init__` to construct the OpenAI SDK with `base_url=settings.dashscope_base_url` and `api_key=settings.dashscope_api_key`; store `self._vision_model` and `self._text_model`
- [x] 2.3 In `parse_expense`, select `self._vision_model` when `image_bytes` is present, otherwise `self._text_model`
- [x] 2.4 Keep `response_format={"type": "json_object"}` and Pydantic `ExpenseParsed` validation unchanged
- [x] 2.5 Fix the data URI prefix to use the actual content type from the upload (fall back to `image/jpeg` if unknown)

## 3. Router adjustments

- [x] 3.1 Verify `app/routers/expenses.py` passes the image's `content_type` through to `parse_expense` (or default to `image/jpeg`); no other router changes expected

## 4. Verify

- [x] 4.1 Run `uv run uvicorn main:app --reload` and confirm the app boots with the new env vars set in `.env`
- [x] 4.2 Exercise `POST /expenses/parse` with text only — confirmed `qwen3-max` was called and response validated as `ExpenseParsed` (DB insert failed due to missing table, not AI)
- [x] 4.3 Exercise `POST /expenses/parse` with an image — confirmed `qwen3-vl-plus-2025-09-23` (current `QWEN_VISION_MODEL`) is called with `response_format` json_object and image_url part; response validates as `ExpenseParsed` {amount: 12.5, category: Food, date: 2026-06-23, description: Lunch}
- [x] 4.4 Exercise `GET /expenses/summary` — confirmed `qwen3-max` returns a non-empty summary (exercised `generate_summary` directly with mock expenses; DB table missing per 4.2 so HTTP endpoint short-circuits on empty month)
- [x] 4.5 Confirm a missing `DASHSCOPE_API_KEY` still causes a fail-fast at import time
