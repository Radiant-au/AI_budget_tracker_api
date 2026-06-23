## Why

Replace the OpenAI dependency with Qwen models served via Alibaba Cloud's DashScope (OpenAI-compatible API). Two distinct models will be used by purpose: a vision model for receipt images, `qwen3-max` for text-to-JSON extraction and summary generation. The current OpenAI path is expensive at vision-token rates and incurs trans-Pacific latency for Asia-Pacific users. DashScope is cheaper (vision tokens included) and in-region for the target audience, with no SDK change required since DashScope exposes an OpenAI-compatible endpoint.

## What Changes

- Swap the AI provider from OpenAI to Alibaba Cloud DashScope.
- Route image inputs through a Qwen vision-capable model (`qwen2.5-vl-72b-instruct` by default).
- Route text-only inputs and summary generation through `qwen3-max`.
- Update `app/config.py` to load DashScope credentials and model names from environment variables.
- Update `.env.example` to expose the new variables and remove the OpenAI-specific ones.
- Keep the existing `AIClient` ABC and `response_format={"type": "json_object"}` behavior unchanged; the only change inside `OpenAIClient` is the SDK constructor (base URL + API key) and model selection per call.
- All Pydantic validation of AI JSON responses remains in place (project rule).

## Capabilities

### New Capabilities

- `qwen-ai-provider`: Configuration and selection of DashScope-hosted Qwen models for vision and text generation tasks, including per-capability model routing and credential management.

### Modified Capabilities

None. The `expenses-api` capability keeps the same request/response contracts and observable behavior; the provider swap is an implementation detail.

## Impact

- `app/ai_client.py` — `OpenAIClient` is renamed or repurposed (name kept for compatibility); constructor accepts a base URL; `parse_expense` and `generate_summary` switch to DashScope model names. Per-call model selection: vision model when image bytes are present, `qwen3-max` otherwise.
- `app/config.py` — Add `dashscope_api_key`, `dashscope_base_url` (default `https://dashscope-intl.aliyuncs.com/compatible-mode/v1`), `qwen_vision_model` (default `qwen2.5-vl-72b-instruct`), `qwen_text_model` (default `qwen3-max`). Remove `ai_api_key` and `ai_model` only if confirmed no longer needed elsewhere; otherwise keep them as fallback for now.
- `.env.example` — Replace `AI_API_KEY` and `AI_MODEL` with the new DashScope variables.
- `pyproject.toml` — No dependency changes (the `openai` SDK is reused against DashScope's OpenAI-compatible endpoint).
- `openspec/specs/expenses-api/spec.md` — No requirement changes; behavior is unchanged from the API consumer's perspective.
