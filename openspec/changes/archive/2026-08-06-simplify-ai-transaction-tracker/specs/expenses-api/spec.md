## REMOVED Requirements

### Requirement: System can parse expense from text or image
**Reason**: The single-user prototype now captures one text-only income or expense transaction and does not support receipt images.
**Migration**: Send JSON text to the transaction parsing endpoint and use the transaction response schema.

### Requirement: System saves parsed expense to database
**Reason**: Expense records and the `expenses` table are replaced by transaction records in the sole `transactions` table.
**Migration**: Create the specified `transactions` table and use the transaction persistence path.

### Requirement: System generates monthly expense summary
**Reason**: Monthly reporting now covers income, expenses, and their calculated balance.
**Migration**: Use the transaction monthly summary response fields: `month`, `summary`, `total_income`, `total_expense`, and `balance`.
