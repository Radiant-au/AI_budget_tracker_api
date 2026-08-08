# Burmese voice-transcription evaluation

This project does not commit voice recordings. Before adding recordings under `evaluation/audio/`, obtain the speaker's consent and remove any personal information that is not required to assess transaction transcription.

Use `evaluation/burmese_transaction_utterances.example.json` as the manifest format. Copy it to a local, untracked manifest and point each `audio_path` to its consented recording. The sample set must cover Myanmar Unicode, kyat amounts, expense and income categories, relative dates, and Burmese-English code switching.

Run the application with the candidate `TRANSCRIPTION_MODEL`, `TRANSCRIPTION_DEVICE`, and `TRANSCRIPTION_COMPUTE_TYPE` values. For every recording, upload it to `POST /transactions/transcribe`, retain the returned `text`, `language`, and `duration_seconds`, and measure end-to-end request latency. Record the results outside the repository if they contain personal data.

Select a production default only after reviewing transcript fidelity and latency for the full consented set. The documented development default is `medium` with `cpu` and `int8`; GPU values must be measured independently rather than assumed equivalent.
