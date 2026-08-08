## Context

The current FastAPI backend accepts a non-empty `TransactionInput.text` at `POST /transactions/parse`, calls the DashScope text model through `AIClient`, validates its JSON with `TransactionParsed`, and stores only the resulting transaction in the existing `transactions` table. It has no audio upload, local ML model, or multipart dependency.

The frontend needs browser microphone input to become text before that established flow. The prototype scope remains one `transactions` table and no audio persistence. Myanmar Unicode and Burmese financial phrases are important quality constraints.

## Goals / Non-Goals

**Goals:**

- Provide a local, configurable faster-whisper transcription boundary for short browser-recorded voice notes.
- Return a transcript that the frontend can display and edit before it submits the existing JSON text request.
- Keep CPU development viable while allowing an NVIDIA GPU deployment configuration.
- Make upload validation, resource consumption, and transcription errors explicit and testable.

**Non-Goals:**

- Streaming partial captions, WebSockets, speaker diarization, translation, or text-to-speech.
- Audio storage, new database tables, or changing the existing transaction persistence schema.
- Calling DashScope from the transcription endpoint or changing the `AIClient` interface.

## Decisions

### Separate transcription from transaction parsing

Add `POST /transactions/transcribe` to accept a multipart audio upload and return a typed `TranscriptionOut`. The frontend records audio, uploads it, shows the returned transcript for approval, then posts that text to the unchanged `/transactions/parse` endpoint.

This retains the current Pydantic-validated LLM boundary and makes transcription errors correctable before financial data is persisted. A combined audio-to-transaction endpoint was rejected because it would hide the transcript, couple ASR and LLM failures, and make `original_text` ambiguous.

### Run faster-whisper as a local singleton service

Introduce a transcription service that owns one `WhisperModel` instance for the process. Instantiate it during application lifespan/startup from settings and inject the service into the router with `Depends`. Execute synchronous model inference in a worker thread so it does not block FastAPI's event loop.

The service uses task `transcribe`, requests Burmese (`my`) by default, enables voice-activity detection, joins completed segments into one trimmed Unicode string, and rejects an empty transcript. The model API's lazy segment generator must be fully consumed before responding.

An in-process singleton is the simplest fit for this single-service prototype. A dedicated inference service was rejected for now because it adds deployment and network complexity without a stated concurrency requirement.

### Make model and upload limits deployment configuration

Add settings for the model identifier, device, compute type, default language, allowed MIME types, maximum upload bytes, maximum audio duration, and model cache location. Defaults target CPU development (`medium`, `cpu`, `int8`); production operators can select a CUDA-compatible model/device/compute type without code changes.

The service SHALL use a managed temporary file for decoding and remove it in all success and failure paths. It SHALL accept the common browser recording MIME types `audio/webm`, `audio/wav`, `audio/mpeg`, and `audio/mp4`; missing, unsupported, oversized, or over-duration uploads are rejected before a transaction is created.

### Treat Burmese quality as measured configuration

Use short real transaction phrases covering Myanmar Unicode, kyat amounts, categories, relative dates, and Burmese-English code switching as an evaluation fixture. Compare candidate model/device configurations for transcript fidelity and latency before selecting a production default. An optional initial prompt may include budget terms, but it does not replace evaluation.

## Risks / Trade-offs

- [Cold start and model download delay] → Pre-provision the configured model cache in deployment and report model-load failures as operational failures; keep a documented CPU configuration for local development.
- [CPU transcription has noticeable latency] → Enforce short audio limits, use `int8`, and expose GPU configuration; defer streaming rather than promising real-time output.
- [Burmese or mixed-language transcription mistakes] → Return editable text, set the `my` language hint, and evaluate with representative voice samples before changing the default model.
- [Audio uploads consume disk, memory, and CPU] → Validate content type and size, impose duration limits after decode, clean temporary files, and add application-level request-rate controls in the deployment layer.
- [Concurrent requests compete for one model] → Serialize or bound transcription work in-process initially; move to a dedicated inference service only when measured load requires it.

## Migration Plan

1. Add the package and settings with conservative CPU defaults; provision the model cache and verify application startup in the target environment.
2. Deploy the new endpoint without changing `/transactions/parse`, database schema, or existing frontend typed-text flow.
3. Enable the frontend record-stop-upload-review-submit path behind its normal client release process.
4. Evaluate Burmese samples and tune the configured model/device settings using measured quality and latency.
5. Roll back by hiding the frontend microphone control and removing the transcription endpoint deployment; existing text transactions remain unaffected and no audio data requires migration.

## Open Questions

- What CPU/GPU and memory are available in the production environment, and what maximum end-to-end latency is acceptable?
- What maximum recording duration and upload size should the frontend enforce to match the user experience and hosting limits?
- Which representative Burmese voice recordings can be used with consent for the acceptance evaluation?
