## Context

New FastAPI backend for AI Budget Tracker. Currently no backend exists (only placeholder main.py). Mobile app needs an API to log expenses via AI and get monthly summaries.

## Goals / Non-Goals

**Goals:**
- Expose two REST endpoints: POST /expenses/parse and GET /expenses/summary
- Integrate with OpenAI to parse natural language and image inputs
- Persist expense records to Supabase PostgreSQL
- Make AI client swappable via abstract interface

**Non-Goals:**
- User authentication and authorization
- Image storage or CDN integration
- Batch operations or webhooks
- Real-time updates

## Decisions

**Decision 1: Lazy Supabase client initialization**
- Why: Avoids import-time failures when env vars are not set (e.g., during testing)
- Trade-off: Minor overhead on first call

**Decision 2: Abstract AIClient with OpenAI implementation**
- Why: Allows swapping to different providers (Claude, Gemini, local LLM) without changing route logic
- Trade-off: Extra abstraction layer for what is currently a single implementation

**Decision 3: Pydantic for AI output validation**
- Why: Ensures AI JSON responses conform to expected schema before DB insert
- Trade-off: AI responses that don't match the schema are rejected (502) rather than partially accepted

**Decision 4: response_format=json_object for OpenAI calls**
- Why: Forces structured JSON output from the LLM, reducing parse errors
- Trade-off: Only works with models that support structured output (gpt-4o, gpt-4o-mini)

## Risks / Trade-offs

- **[Risk] OpenAI API downtime** → Mitigation: Catch exceptions and return 502, add retry logic later
- **[Risk] AI hallucination of expense data** → Mitigation: Pydantic validation gates all inserts
- **[Risk] Image size limits** → Mitigation: Rely on default FastAPI/uvicorn limits initially, add configurable size limit later
