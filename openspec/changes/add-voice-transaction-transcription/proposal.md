## Why

Users can describe income and expenses more naturally by voice, but the backend currently accepts only typed text. Local faster-whisper transcription will convert a browser-recorded voice note into Myanmar Unicode text before the existing LLM transaction parsing flow, without sending audio to a third-party transcription provider.

## What Changes

- Add a multipart audio transcription endpoint that returns an editable Myanmar Unicode transcript and basic transcription metadata.
- Run a locally hosted faster-whisper model with configurable model, device, compute type, and language settings.
- Preserve the existing text-only transaction parsing endpoint and database schema: the frontend submits the approved transcript to `/transactions/parse` as it does for typed input.
- Add validation and operational safeguards for uploaded audio, including supported media types, size and duration limits, safe temporary-file cleanup, and clear client-facing errors.
- Add a Burmese transaction-phrase evaluation fixture/process to select and verify the default speech model.

## Non-goals

- Live streaming captions, WebSockets, speaker diarization, translation, or text-to-speech.
- Direct audio-to-transaction persistence or changes to the single `transactions` table.
- Replacing the DashScope LLM parser or changing its Pydantic validation contract.

## Capabilities

### New Capabilities

- `voice-transaction-transcription`: Accept browser-recorded audio and transcribe it locally into validated Myanmar Unicode text for the existing transaction text flow.

### Modified Capabilities

- `transaction-tracker-api`: Clarify that an approved speech transcript can be submitted through the existing text transaction parsing contract while audio itself is not persisted.

## Impact

- Affected API/router: `app/routers/transactions.py` (or a dedicated transcription router mounted by `main.py`) and OpenAPI documentation.
- Affected application code: new transcription service, request/response Pydantic models, configuration, and error mapping.
- Dependencies: `faster-whisper` for local ASR and `python-multipart` for FastAPI file uploads.
- Runtime: local model download/cache, CPU or NVIDIA GPU capacity, temporary upload storage, and frontend microphone upload integration.
