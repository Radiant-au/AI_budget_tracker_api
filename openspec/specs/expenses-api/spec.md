## Purpose

The expenses-api capability provides a REST API for mobile app users to log expenses via text descriptions or receipt images, and receive AI-generated monthly spending summaries. It replaces manual expense data entry with natural-language and image-based input.

## Requirements

### Requirement: System can parse expense from text or image
The system SHALL accept a text description or receipt image and return structured expense data.

#### Scenario: Parse from text
- **WHEN** user sends text "spent $12.50 on lunch at Subway"
- **THEN** system returns `{"amount": 12.50, "category": "Food & Dining", "date": "2026-06-14", "description": "Lunch at Subway"}`

#### Scenario: Parse from image
- **WHEN** user uploads a receipt image
- **THEN** system returns structured expense data extracted from the image

#### Scenario: Missing input
- **WHEN** user sends neither text nor image
- **THEN** system returns 422 error

#### Scenario: Malformed AI response
- **WHEN** AI returns invalid or empty JSON
- **THEN** system returns 502 error

### Requirement: System saves parsed expense to database
The system SHALL persist each successfully parsed expense to Supabase.

#### Scenario: Successful save
- **WHEN** AI returns valid expense data
- **THEN** system inserts a row into the `expenses` table and returns 201 with the saved record including `id` and `created_at`

### Requirement: System generates monthly expense summary
The system SHALL query expenses for a given month and return an AI-generated text summary.

#### Scenario: Month with expenses
- **WHEN** user requests summary for June 2026 and there are expenses in that month
- **THEN** system returns a summary with total amount, expense count, and AI-generated text

#### Scenario: Month with no expenses
- **WHEN** user requests summary for a month with no expenses
- **THEN** system returns summary stating no expenses recorded

#### Scenario: Invalid month format
- **WHEN** user provides month not in YYYY-MM format
- **THEN** system returns 422 error
