## Why

The current prototype only records expenses and accepts receipt images, so it cannot represent a user's basic cash flow or reliably preserve the original Burmese transaction statement. A smaller text-only transaction model makes the project easier to demonstrate and maintain for a single-user university prototype.

## What Changes

- **BREAKING** Replace the expense-only API, schemas, database helpers, and `expenses` table usage with transaction equivalents backed solely by a `transactions` table.
- **BREAKING** Remove receipt/image input and accept one required natural-language text input per transaction.
- Add `income` and `expense` transaction types through a Python enum, and represent monetary values as `Decimal`.
- Require AI parsing to return one structured transaction, preserving the original Burmese or English input text and selecting from preferred categories whenever possible.
- Replace the expense-only monthly result with income, expense, and balance totals, where balance equals total income minus total expense.
- Rename all Pydantic `Expense*` schemas to the specified `Transaction*` schemas and retain structured error responses.
- Add a copy-and-run Supabase SQL script at `schema/transactions.sql` that creates the sole `transactions` table with the required fields and prototype-safe constraints.

## Capabilities

### New Capabilities

- `transaction-tracker-api`: Text-only single-user AI transaction capture and monthly income/expense summary behavior.

### Modified Capabilities

- `expenses-api`: Remove the legacy expense and receipt-image API requirements as they are superseded by `transaction-tracker-api`.

## Impact

- Affected code: `app/models.py`, `app/ai_client.py`, `app/database.py`, `app/routers/expenses.py`, router imports in `main.py`, `schema/transactions.sql`, and project OpenSpec configuration/specifications.
- API and database contract changes: the expense route/table/fields are replaced by a text-only transaction route/table/fields; existing expense clients and table schema must migrate together.
- No new dependency, user identity, account, wallet, budget, receipt, or category-table support is introduced.

## Non-goals

- Multi-user authentication, user profiles, accounts, wallets, budgets, receipts, and separate category management are out of scope.
- Historical migration of existing `expenses` data and an automated database migration tool are not included in this prototype change.
