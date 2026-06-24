## Context

The current implementation uses `OpenAIClient` from the `openai` Python SDK to call OpenAI's `chat.completions` endpoint with `gpt-4o` (configurable via `ai_model`). Both text and image inputs go through the same model call. The endpoint URL is hardcoded to OpenAI; the API key comes from `AI_API_KEY`. Vision inputs are sent as base64-encoded data URIs with the prefix `data:image/jpeg;base64,` regardless of actual upload MIME type.

The proposed swap is to Alibaba Cloud's DashScope, which exposes an OpenAI-compatible endpoint at `https://dashscope-intl.aliyuncs.com/compatible-mode/v1`. The OpenAI Python SDK supports custom `base_url`, so no SDK swap is required. Two distinct Qwen models will be used by purpose: `qwen2.5-vl-72b-instruct` (vision-capable) for image inputs, `qwen3-max` for text-only inputs and summary generation. All AI JSON responses continue to be validated through the existing Pydantic `ExpenseParsed` model, per the project rule in `openspec/config.yaml`.

## Goals / Non-Goals

**Goals:**
- Replace the OpenAI provider with DashScope-hosted Qwen models.
- Route image inputs to a vision-capable Qwen model and text-only inputs to `qwen3-max`.
- Minimize the code change footprint: keep the `AIClient` ABC, the `response_format={"type": "json_object"}` flag, and the Pydantic validation pipeline unchanged.
- Make endpoint, credentials, and per-purpose model names configurable via environment variables.

**Non-Goals:**
- Adding image pre-processing (resize, compression) — separate change.
- Adding structured logging of (input, output) pairs for quality monitoring — separate change.
- Multi-provider routing or fallback to OpenAI — explicitly out per user decision.
- Switching to DashScope's native Python SDK — the OpenAI-compatible endpoint is sufficient.
- Renaming the file `app/ai_client.py` or restructuring the ABC.

## Decisions

### Decision: Reuse the `openai` Python SDK with a custom `base_url`

**Rationale:** DashScope's OpenAI-compatible mode means the existing `openai` SDK can target it by setting `base_url` and `api_key` on the `OpenAI()` constructor. This keeps `pyproject.toml` unchanged and limits the diff to the constructor and model names.

**Alternatives considered:**
- `dashscope` native SDK — would add a dependency and require rewriting call sites to use a different message format. The OpenAI-compatible path is officially supported and sufficient for this use case.
- Direct HTTP via `httpx` — no upside; the SDK already handles auth, retries, and streaming headers.

### Decision: Per-call model selection in `parse_expense`

**Rationale:** `parse_expense` takes both `text` and `image_bytes` and needs to pick the right model. The decision rule is: if `image_bytes` is present, use the vision model; otherwise, use `qwen3-max`. Implemented as a conditional inside the method, reading from `self._vision_model` and `self._text_model`.

**Alternatives considered:**
- Always use the vision model — wastes cost on text-only inputs and may not be optimal for structured text extraction.
- Always use `qwen3-max` — fails on image inputs (text-only model).
- Build a router class — overkill for a binary switch.

### Decision: Rename `OpenAIClient` to `DashScopeClient` and update the factory

**Rationale:** The class name no longer reflects the implementation. Renaming makes the new provider obvious to future readers and prevents the dead-name trap. The `get_ai_client()` factory still returns the `AIClient` type, so callers in the router are unchanged.

**Alternatives considered:**
- Keep the name `OpenAIClient` — confusing; the class no longer talks to OpenAI.
- Rename to `QwenClient` — slightly less accurate since DashScope is the gateway, not Qwen itself.

### Decision: Default endpoint to DashScope international (`dashscope-intl`)

**Rationale:** The international endpoint serves users outside mainland China and is the safer default for the APAC mobile-app audience. It is overridable via `DASHSCOPE_BASE_URL` for users who need the China endpoint or a self-hosted gateway.

**Alternatives considered:**
- Default to China endpoint (`dashscope.aliyun.com`) — wrong default for non-China APAC users; many regions cannot reach it reliably.
- No default — forces every deployment to set it; unnecessary friction.

### Decision: Use the actual upload MIME type for the data URI prefix

**Rationale:** The current code hardcodes `data:image/jpeg;base64,` even for PNG or HEIC uploads, which causes DashScope to misinterpret the bytes. Reading `image.content_type` from the FastAPI `UploadFile` and using it in the prefix is a one-line fix that prevents silent failures.

**Alternatives considered:**
- Force everything to JPEG server-side — out of scope (separate image-processing change).
- Keep the lie and hope — current behavior; would surface as occasional extraction failures.

### Decision: Keep `response_format={"type": "json_object"}` on every call

**Rationale:** DashScope's OpenAI-compatible endpoint supports this flag for both `qwen2.5-vl-72b-instruct` and `qwen3-max`. It is a strict superset of free-form completion and is the existing behavior. Removing it would be a regression.

## Risks / Trade-offs

- **DashScope-compatible endpoint semantics may diverge from OpenAI over time** → Mitigation: pin model versions in config (e.g., `qwen2.5-vl-72b-instruct`, not bare `qwen2.5-vl`); add a smoke test that calls the endpoint on deploy.
- **Qwen model names change frequently; aliases may break** → Mitigation: env-var-driven model names; documented defaults in `.env.example`; failure surfaces as a clear 502 from the SDK.
- **No OpenAI fallback means a DashScope outage breaks the API** → Mitigation: acceptable per user decision; document the dependency clearly in `README` (out of scope for this change) and add a health-check endpoint if needed later.
- **`qwen3-max` JSON mode behavior on edge cases (e.g., non-English receipts, ambiguous dates) is unverified at this scale** → Mitigation: Pydantic validation will surface any malformed JSON as a 502; the existing `ValueError` → 502 path catches it.
- **Per-call model selection adds a conditional inside `parse_expense`** → Mitigation: keep the selection logic in one place (the method), with explicit comments at the call site.

## Migration Plan

1. Add new env vars to `.env.example` (`DASHSCOPE_API_KEY`, `DASHSCOPE_BASE_URL`, `QWEN_VISION_MODEL`, `QWEN_TEXT_MODEL`).
2. Update `app/config.py` to load the new vars with sensible defaults.
3. Refactor `app/ai_client.py`: rename the class, update the constructor, switch model selection per call.
4. Run `uv run uvicorn main:app --reload` and exercise both `POST /expenses/parse` (text and image) and `GET /expenses/summary` against a sandbox DashScope key.
5. Roll back by reverting the commit; no schema or DB changes, so rollback is a single revert.

## Open Questions

- Should `AI_API_KEY` and `AI_MODEL` be removed from `Settings`, or kept as legacy fallbacks for a transition period? Default plan: remove; revisit if other code paths depend on them.
- Should the `expenses-api` spec be amended to mention that the AI provider is configurable, or is that an implementation detail not worth a spec entry? Default plan: leave the spec untouched.
