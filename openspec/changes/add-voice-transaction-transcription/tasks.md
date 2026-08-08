## 1. Dependencies and configuration

- [x] 1.1 Add `faster-whisper` and `python-multipart` to the managed project dependencies, sync the environment, and verify the transcription imports.
- [x] 1.2 Add typed settings and `.env.example` documentation for the transcription model, device, compute type, language, cache directory, audio MIME allowlist, upload-byte limit, and decoded-duration limit; verify default CPU settings load.

## 2. Local transcription service

- [x] 2.1 Create a reusable faster-whisper transcription service that initializes one configured model per application process and exposes a typed transcription result.
- [x] 2.2 Implement safe temporary-file handling, MIME and byte validation, decoded-duration enforcement, voice-activity detection, full segment consumption, Myanmar Unicode transcript normalization, and cleanup on all error paths.
- [x] 2.3 Ensure synchronous model work runs outside FastAPI's async event loop and map model/decode failures to clear typed HTTP errors; verify each failure with a local request.

## 3. API integration

- [x] 3.1 Add Pydantic transcription response and error schemas, plus a multipart `POST /transactions/transcribe` endpoint using dependency injection for the transcription service.
- [x] 3.2 Mount and document the endpoint so OpenAPI `/docs` shows required `audio` upload input and returned transcript metadata; verify a supported upload returns no database write or LLM call.
- [x] 3.3 Verify `/transactions/parse` remains JSON text-only and accepts an approved Myanmar Unicode transcript exactly as typed input.

## 4. Burmese quality and operational validation

- [x] 4.1 Add a consented Burmese transaction-utterance evaluation fixture or documented runner covering kyat amounts, categories, relative dates, and Burmese-English code switching.
- [ ] 4.2 Run and record the candidate CPU and, when available, GPU model configuration, transcript results, and latency; select the production default from those measurements.
- [ ] 4.3 Run the available local validation: application startup, API requests for valid/unsupported/oversized/over-duration audio, existing transaction parsing, and `openspec validate --changes`.
