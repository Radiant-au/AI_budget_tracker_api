## Why

Mobile app users need a way to log expenses by simply describing them in text or snapping a receipt photo, without manual form-filling. A monthly text summary of spending is also needed.

## What Changes

- New FastAPI backend with two AI-powered endpoints
- `POST /expenses/parse` — accepts text or image → AI extracts JSON → saves to Supabase
- `GET /expenses/summary` — queries DB for a month → AI generates plain-text summary
- New `app/` package with config, models, database, AI client, and routers

## Capabilities

### New Capabilities
- `expenses-api`: REST API for parsing expenses and generating monthly summaries

### Modified Capabilities
- None (initial setup)

## Impact

- New Python dependencies: fastapi, uvicorn, supabase, openai, pydantic-settings, python-multipart
- Requires Supabase `expenses` table with columns: id, amount, category, date, description, created_at
- Requires OpenAI API key for AI inference
