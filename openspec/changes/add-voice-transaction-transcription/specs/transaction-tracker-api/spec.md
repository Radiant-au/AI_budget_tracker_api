## MODIFIED Requirements

### Requirement: System accepts one text-only transaction input
The system SHALL expose a transaction parsing endpoint that accepts a JSON `TransactionInput` with one non-empty natural-language `text` field and SHALL not accept receipt or other image input. A client MAY obtain approved text from the separate voice transcription capability before submitting this same JSON text input; `/transactions/parse` SHALL continue to receive text rather than audio.

#### Scenario: Burmese expense text is accepted
- **WHEN** a client submits `{"text": "ငါဒီနေ့ မနက်စာကို 1500 ကျပ်ဖိုး စားခဲ့တယ်"}`
- **THEN** the system sends the text to the AI transaction parser and creates one transaction

#### Scenario: Approved voice transcript is parsed as text
- **WHEN** a client submits an approved Myanmar Unicode transcript returned by the voice transcription capability as `TransactionInput.text`
- **THEN** the system sends that text to the AI transaction parser and creates one transaction without receiving or storing audio

#### Scenario: Missing transaction text is rejected
- **WHEN** a client submits a missing or empty transaction text field
- **THEN** the system returns a 422 validation error
