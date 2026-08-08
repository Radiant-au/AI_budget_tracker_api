## 1. Transaction schema and persistence contract

- [x] 1.1 Replace the `Expense*` Pydantic models in `app/models.py` with `TransactionType`, `TransactionInput`, `TransactionParsed`, `TransactionCreate`, `TransactionOut`, `MonthlySummary`, and `ErrorResponse`; define `DEFAULT_CATEGORIES` and use constrained Decimal monetary fields. Verify schema validation in a Python shell or through `/docs`.
- [x] 1.2 Replace `insert_expense` and `query_expenses_by_month` with transaction-named Supabase helpers that exclusively insert/query the `transactions` table and filter by `transaction_date`. Verify the helper/table payload contract against the specified fields.
- [ ] 1.3 Add `schema/transactions.sql` as an idempotent copy-and-run Supabase script that creates only the prototype `transactions` table, its transaction-date index, and the required type/category/positive-amount constraints. Run it in the Supabase SQL Editor and verify an inserted Burmese `original_text` round-trips unchanged.

## 2. AI transaction parsing and monthly narrative

- [x] 2.1 Update the `AIClient` abstract contract and DashScope implementation to parse one text-only `TransactionParsed`, removing all image/receipt/base64/vision logic. Verify a mocked or live Burmese breakfast request produces a Pydantic-valid expense transaction.
- [x] 2.2 Update the AI parse prompt to require `income` or `expense`, resolve relative dates to ISO dates, and normalize to `DEFAULT_CATEGORIES`, including meal descriptions to `Food`. Verify salary and Burmese breakfast examples through the parse endpoint or curl.
- [x] 2.3 Update summary generation to accept monthly transactions of both types and request a concise income-and-spending narrative. Verify a mixed income/expense month returns a summary text.

## 3. Transaction API and deterministic totals

- [x] 3.1 Replace the expense router endpoint with a transaction-named JSON endpoint using `TransactionInput`, preserving the exact input as `original_text`, validating AI output, saving `TransactionCreate`, and returning `TransactionOut`. Verify with `/docs` or curl that image fields are no longer accepted and valid text returns 201.
- [x] 3.2 Update the monthly summary endpoint to read transactions, accumulate Decimal income and expense totals by `TransactionType`, calculate `balance = total_income - total_expense`, and return the requested `MonthlySummary` fields. Verify mixed, empty, and invalid-month requests through `/docs` or curl.
- [x] 3.3 Update `main.py`, router module names/imports, and any remaining application references so no runtime `Expense` symbols or `expenses` table access remain. Verify the generated OpenAPI routes and imports in `/docs`.

## 4. Startup verification

- [x] 4.1 Run a type-oriented compile/import check appropriate to the configured project (without adding a new test or lint tool), then start `uv run python -m app` with a valid `.env` and confirm it starts without import errors.
- [x] 4.2 Manually exercise the documented parse and summary scenarios through `/docs` or curl, including the Burmese example, income, empty month, invalid month, and malformed AI response handling; record any external-service limitation separately from code validation.
