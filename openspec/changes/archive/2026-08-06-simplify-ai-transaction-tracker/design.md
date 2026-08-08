## Context

The existing FastAPI prototype accepts multipart text or receipt-image input, asks the AI service for one or more expense records, stores them in `expenses`, and reports an expense-only monthly total. Its Pydantic schemas use `Expense*` names and `float` monetary fields. The requested university prototype is single-user and only needs text-driven income and expense tracking, including Burmese natural-language input.

## Goals / Non-Goals

**Goals:**

- Replace the expense-specific data path with one text-only transaction path backed by one `transactions` table.
- Use the exact requested Pydantic schema family, a `TransactionType` Python enum, and `Decimal` for all monetary model and total calculations.
- Preserve the submitted text verbatim, have the AI normalize categories to the supplied preferred list, and provide a monthly income/expense/balance summary.
- Keep the existing dependency-injected AI client and simple Supabase helper-function architecture.

**Non-Goals:**

- User identity, authentication, accounts, wallets, budgets, receipts, category CRUD/tables, or analytics beyond the requested monthly summary.
- Receipt/image parsing, multi-transaction splitting from one input, historical `expenses` data migration, or an ORM/migration framework.

## Decisions

### Replace rather than adapt the expense API

Expose a transaction-named text-only endpoint and helper functions, remove all runtime `Expense` model references, and use `transactions` as the only accessed table. This makes the code and external contract match the prototype's concept rather than retaining misleading compatibility names. Keeping `/expenses` as an alias was considered, but rejected because it perpetuates an expense-only API and violates the requested complete rename.

### Use a JSON request body with one required text field

`TransactionInput` will be the endpoint body model with a non-empty `text` field. Removing `Form`, `File`, and `UploadFile` eliminates the former multipart/image surface. Keeping optional form text was considered, but rejected because the prototype no longer needs multipart transport and a typed body makes the request contract simpler.

### Parse one transaction and validate it before persistence

`AIClient.parse_transaction(text)` will return one `TransactionParsed`; `TransactionCreate` will combine the original submitted text with validated parsed fields before insert; `TransactionOut` will model the saved record. The AI prompt will explicitly accept Burmese (Myanmar Unicode), require `income` or `expense`, resolve relative dates such as “today” to `YYYY-MM-DD`, and instruct the model to choose one `DEFAULT_CATEGORIES` value whenever applicable. Pydantic validation remains mandatory for every AI JSON response. Returning multiple records was considered, but rejected to keep one natural-language statement mapped to one prototype transaction.

### Represent money as Decimal end-to-end in application models

`amount`, `total_income`, `total_expense`, and `balance` use `Decimal` with a positive amount constraint for transactions. Python computes `balance = total_income - total_expense` from separately accumulated Decimal values; response serialization follows Pydantic's normal Decimal-safe JSON encoding. Floats and database-side summary arithmetic were considered, but rejected to avoid binary rounding and to make the required balance formula explicit.

### Keep categories as constrained AI output, not data entities

Define `DEFAULT_CATEGORIES` in the schema/model layer and include it in the parse prompt. The AI normalizes related descriptions such as Breakfast, Meal, and Morning Food to `Food`; unfamiliar cases use `Other`. A database category table or user-managed category list was considered, but rejected as out of scope.

### Summarize all transaction types from the single table

The monthly query filters `transaction_date`, returns only rows in that month, and the router separates records by `TransactionType`. The AI receives the month's transactions for a short narrative summary, while deterministic Decimal totals and balance are calculated in application code. This keeps summary values reliable even when the narrative generator is unavailable or varies.

### Provide an idempotent copy-and-run Supabase schema script

Add `schema/transactions.sql` as the prototype's database setup artifact. It uses `create table if not exists`, an identity primary key, `numeric(12, 2)` for Decimal-compatible amounts, the specified table fields, and checks for the two transaction types and preferred category values. An index on `transaction_date` supports the only query pattern. A database enum, separate categories table, or migration framework was considered, but rejected to keep setup to one pasteable script and avoid additional database objects.

## Risks / Trade-offs

- [Existing clients and `expenses` table schema no longer match] → Document this as a breaking prototype change and update all backend references together before deployment.
- [AI emits a non-preferred category, invalid type, date, or amount] → Give an explicit JSON/category prompt and reject malformed output through `TransactionParsed` validation with the existing 502 behavior.
- [Supabase returns numeric values as strings or floats] → Construct response models and Decimal totals through Pydantic/`Decimal` conversion rather than raw arithmetic.
- [Relative Burmese date understanding depends on the AI] → Prompt for an ISO date resolved using the server's current date; the database always receives a concrete `transaction_date`.
- [No migration is included] → Treat this as a prototype schema reset; create the `transactions` table with the specified columns before running the updated backend.

## Migration Plan

1. Copy and run `schema/transactions.sql` in the Supabase SQL Editor to create the single `transactions` table with `id`, `original_text`, numeric `amount`, enum-compatible/string `transaction_type`, `category`, `description`, `transaction_date`, and `created_at` columns.
2. Deploy the code change that exclusively writes and queries that table; no code path accesses `expenses`.
3. Update the mobile/client request target and body to send a JSON `TransactionInput` to the transaction endpoint.
4. Validate one Burmese expense, one income, an empty month, and a mixed monthly summary through `/docs` or curl.
5. Roll back by redeploying the former backend only if the old `expenses` table and legacy client remain available; data written only to `transactions` will not appear in the rollback version.

## Open Questions

- None for the minimal prototype. The implementation will use the server date when resolving “today” in AI prompts and will keep the `transaction_type` database column compatible with the enum's string values.
