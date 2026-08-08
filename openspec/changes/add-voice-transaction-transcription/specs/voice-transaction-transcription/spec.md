## ADDED Requirements

### Requirement: System transcribes a short voice note locally
The system SHALL expose `POST /transactions/transcribe` as a multipart endpoint that accepts one `audio` file and returns a Pydantic-validated transcription response containing non-empty `text`, `language`, and `duration_seconds`. The endpoint SHALL use a locally hosted faster-whisper model and SHALL transcribe rather than translate audio.

#### Scenario: Browser voice recording is transcribed
- **WHEN** a client uploads a supported short browser-recorded audio file containing Burmese speech
- **THEN** the system returns the Myanmar Unicode transcript, the transcription language, and the decoded audio duration without creating a transaction

#### Scenario: Mixed Burmese and English transaction speech is transcribed
- **WHEN** a client uploads supported audio containing Burmese transaction speech with English terms
- **THEN** the system returns the transcript as text for client review and does not translate it to English

### Requirement: System validates and bounds audio uploads
The system SHALL accept only configured supported audio MIME types, enforce configured maximum upload byte and decoded-duration limits, and delete temporary upload files after every transcription attempt. The system SHALL reject missing, unsupported, oversized, or over-duration audio with a typed client error and SHALL not invoke the LLM or database for rejected uploads.

#### Scenario: Unsupported upload is rejected
- **WHEN** a client uploads a file whose MIME type is not in the configured audio allowlist
- **THEN** the system returns a client error identifying the unsupported audio type and does not create a temporary retained file, transaction, or LLM request

#### Scenario: Audio exceeds the configured limit
- **WHEN** a client uploads audio exceeding the configured byte or decoded-duration limit
- **THEN** the system returns a client error and removes any temporary file without creating a transaction or invoking the LLM

### Requirement: Transcription service is configurable and process-safe
The system SHALL load one reusable faster-whisper model per application process from configuration. Configuration SHALL include model identifier, device, compute type, default transcription language, model cache location, allowed MIME types, maximum upload bytes, and maximum audio duration. Synchronous transcription SHALL execute outside the asynchronous request event loop.

#### Scenario: CPU development configuration is used
- **WHEN** the application runs with its default transcription settings
- **THEN** the system uses the documented CPU-compatible model configuration and can transcribe a supported upload without requiring an NVIDIA GPU

#### Scenario: GPU configuration is selected
- **WHEN** an operator configures a CUDA-capable device and compatible compute type
- **THEN** the system initializes faster-whisper with those configured values without changing API behaviour

### Requirement: Transcript quality is evaluated for transaction vocabulary
The project SHALL provide a documented or automated evaluation process using consented Burmese transaction utterances that include kyat amounts, categories, relative dates, and Burmese-English code switching. The process SHALL record the model configuration, transcript results, and latency before a production default is selected.

#### Scenario: Candidate model is evaluated
- **WHEN** a developer evaluates a candidate faster-whisper configuration against the Burmese transaction sample set
- **THEN** the evaluation records the configuration, each expected and produced transcript, and observed transcription latency
