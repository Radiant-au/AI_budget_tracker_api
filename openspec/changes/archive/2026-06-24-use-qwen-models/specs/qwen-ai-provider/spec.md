## Purpose

The qwen-ai-provider capability configures the system's access to Alibaba Cloud DashScope-hosted Qwen models and selects which model serves which kind of request. It centralizes credentials, endpoint selection, and per-capability model routing so the rest of the codebase can stay provider-agnostic.

## Requirements

### Requirement: System authenticates to DashScope using an API key
The system SHALL authenticate to DashScope using an API key loaded from the `DASHSCOPE_API_KEY` environment variable.

#### Scenario: API key is configured
- **WHEN** the application starts with `DASHSCOPE_API_KEY` set
- **THEN** the AI client uses that key to authenticate against DashScope

#### Scenario: API key is missing
- **WHEN** the application starts without `DASHSCOPE_API_KEY`
- **THEN** the application fails fast at import time with a clear configuration error

### Requirement: System targets the DashScope OpenAI-compatible endpoint
The system SHALL send all AI requests to the URL specified by the `DASHSCOPE_BASE_URL` environment variable, defaulting to `https://dashscope-intl.aliyuncs.com/compatible-mode/v1`.

#### Scenario: Default endpoint in use
- **WHEN** `DASHSCOPE_BASE_URL` is not set
- **THEN** the AI client targets the international DashScope endpoint

#### Scenario: Custom endpoint override
- **WHEN** `DASHSCOPE_BASE_URL` is set to a different URL
- **THEN** the AI client targets that URL

### Requirement: System routes image inputs to a vision-capable Qwen model
The system SHALL send requests that include image bytes to the model named by the `QWEN_VISION_MODEL` environment variable, defaulting to `qwen2.5-vl-72b-instruct`.

#### Scenario: Request includes an image
- **WHEN** the expense parser receives a request with image bytes
- **THEN** it calls the vision-capable Qwen model with both the text and the image content

#### Scenario: Custom vision model override
- **WHEN** `QWEN_VISION_MODEL` is set to a different model name
- **THEN** image-bearing requests target that model instead

### Requirement: System routes text-only inputs to qwen3-max
The system SHALL send text-only requests and summary-generation requests to the model named by the `QWEN_TEXT_MODEL` environment variable, defaulting to `qwen3-max`.

#### Scenario: Text-only parse request
- **WHEN** the expense parser receives a request with text and no image
- **THEN** it calls the text model with the text content

#### Scenario: Monthly summary request
- **WHEN** the summary endpoint builds a prompt from a list of expenses
- **THEN** it calls the text model to generate the summary

#### Scenario: Custom text model override
- **WHEN** `QWEN_TEXT_MODEL` is set to a different model name
- **THEN** text-only and summary requests target that model instead

### Requirement: System requests JSON-object response format from Qwen
The system SHALL set `response_format={"type": "json_object"}` on every Qwen call that expects a structured expense payload, and SHALL validate the response body against the Pydantic `ExpenseParsed` model.

#### Scenario: Structured parse call
- **WHEN** the AI client sends a parse request
- **THEN** the request includes the JSON-object response format and the response is validated as `ExpenseParsed` before being returned

#### Scenario: Malformed AI response
- **WHEN** the Qwen model returns a response that fails Pydantic validation
- **THEN** the system raises an error and the calling endpoint returns 502
