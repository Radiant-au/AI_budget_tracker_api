## Purpose

The transaction-tracker-api capability provides a minimal single-user transaction API for text-only Burmese-capable income and expense tracking. It parses natural-language transactions through AI, persists them in the sole `transactions` table, and returns deterministic monthly income, expense, and balance totals.

## Requirements

### Requirement: System accepts one text-only transaction input
The system SHALL expose a transaction parsing endpoint that accepts a JSON `TransactionInput` with one non-empty natural-language `text` field and SHALL not accept receipt or other image input.

#### Scenario: Burmese expense text is accepted
- **WHEN** a client submits `{"text": "ငါဒီနေ့ မနက်စာကို 1500 ကျပ်ဖိုး စားခဲ့တယ်"}`
- **THEN** the system sends the text to the AI transaction parser and creates one transaction

#### Scenario: Missing transaction text is rejected
- **WHEN** a client submits a missing or empty transaction text field
- **THEN** the system returns a 422 validation error

### Requirement: System parses and normalizes one transaction through AI
The system SHALL validate every AI JSON response with `TransactionParsed`, which contains a positive Decimal `amount`, a `TransactionType` of `income` or `expense`, a non-empty `category` and `description`, and a concrete `transaction_date`. The AI parser SHALL support Burmese (Myanmar Unicode) input and use a preferred category from `DEFAULT_CATEGORIES` whenever one fits; related meal descriptions such as Breakfast, Meal, and Morning Food SHALL normalize to `Food`.

#### Scenario: Burmese breakfast expense is parsed
- **WHEN** the submitted text is “ငါဒီနေ့ မနက်စာကို 1500 ကျပ်ဖိုး စားခဲ့တယ်”
- **THEN** the parsed transaction has amount `1500`, transaction type `expense`, category `Food`, description `မနက်စာ`, and the server-date-resolved transaction date for today

#### Scenario: Income type is parsed
- **WHEN** the submitted text describes receiving salary
- **THEN** the parsed transaction has transaction type `income` and category `Salary` when applicable

#### Scenario: Invalid AI JSON is rejected
- **WHEN** the AI returns empty, malformed, or schema-invalid JSON
- **THEN** the system returns a 502 error and does not create a transaction

### Requirement: System persists one transaction in the transactions table
The system SHALL persist only to the `transactions` table. Each created record SHALL contain `id`, `original_text`, Decimal `amount`, `transaction_type`, `category`, `description`, `transaction_date`, and `created_at`; `original_text` SHALL exactly preserve the submitted natural-language text.

#### Scenario: Parsed transaction is saved
- **WHEN** the AI returns a valid parsed transaction
- **THEN** the system inserts one row into `transactions` and returns a `TransactionOut` record with its `id` and `created_at`

### Requirement: Project provides a runnable transaction schema script
The project SHALL provide `schema/transactions.sql` as an idempotent script that creates only the `transactions` table and its transaction-date index. The table SHALL contain `id`, `original_text`, `amount`, `transaction_type`, `category`, `description`, `transaction_date`, and `created_at`; it SHALL constrain amounts to positive values, transaction types to `income` or `expense`, and categories to `DEFAULT_CATEGORIES` values.

#### Scenario: Supabase table is created from the script
- **WHEN** a developer copies `schema/transactions.sql` into the Supabase SQL Editor and runs it
- **THEN** the required `transactions` table and transaction-date index are available without creating user, account, wallet, budget, receipt, or category tables

### Requirement: System provides a monthly transaction summary
The system SHALL query transactions by `transaction_date` for a requested `YYYY-MM` month, use the AI to generate a brief summary, and return `MonthlySummary` with `month`, `summary`, Decimal `total_income`, Decimal `total_expense`, and Decimal `balance`. The system SHALL calculate `balance = total_income - total_expense`.

#### Scenario: Month has income and expenses
- **WHEN** a requested month contains both income and expense transactions
- **THEN** the response contains totals separated by transaction type and a balance equal to total income minus total expense

#### Scenario: Month has no transactions
- **WHEN** a requested month has no transaction rows
- **THEN** the response has zero Decimal income, expense, and balance totals and states that no transactions were recorded

#### Scenario: Invalid month is rejected
- **WHEN** a client supplies a month outside `YYYY-MM`
- **THEN** the system returns a 422 error
