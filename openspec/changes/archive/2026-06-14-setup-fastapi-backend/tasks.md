## 1. Project Setup

- [x] 1.1 Update pyproject.toml with FastAPI and dependencies
- [x] 1.2 Create app package structure (app/, app/routers/)
- [x] 1.3 Create .env.example

## 2. Core Modules

- [x] 2.1 Create config.py (pydantic-settings, env-based config)
- [x] 2.2 Create models.py (Pydantic request/response models)
- [x] 2.3 Create database.py (lazy Supabase client, insert_expense, query_expenses_by_month)
- [x] 2.4 Create ai_client.py (abstract AIClient + OpenAIClient implementation)

## 3. API Endpoints

- [x] 3.1 Create POST /expenses/parse endpoint
- [x] 3.2 Create GET /expenses/summary endpoint
- [x] 3.3 Rewrite main.py as FastAPI entry point with CORS and router

## 4. Documentation

- [x] 4.1 Create openspec/specs/expenses-api.md (API specification)
- [x] 4.2 Create implement/README.md (code walkthrough)
