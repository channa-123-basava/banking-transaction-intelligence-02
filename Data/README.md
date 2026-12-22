# Synthetic Banking Transaction Intelligence Dataset

All records in this package are fictional and generated for education/hackathon practice.
They do not represent real people, accounts, branches, merchants, or banking activity.

## Files
- customers.csv: customer master (320 rows)
- accounts.csv: account master (420 rows)
- branches.csv: branch master (12 rows)
- transactions.csv: transaction logs (1,503 rows; at least 1,000 as requested)

## Transaction columns
transaction_id, account_id, transaction_date, transaction_time, transaction_type,
transaction_amount, transaction_mode, merchant_name, transaction_location,
transaction_status

## Intentionally included test cases
- Duplicate transaction IDs (including exact duplicates and one conflicting duplicate)
- Missing/unknown account references
- Negative amounts (possible refund/reversal; do not automatically delete)
- Zero and malformed amounts
- Invalid transaction type, mode, status, date and time
- Inactive and blocked account activity
- High-value transaction
- More than 10 transactions in a short period/day
- Repeated failures followed by success
- Distant locations in a short interval
- High debit activity relative to a typical account pattern

## Suggested handling
Keep raw files unchanged. Write cleaned, invalid, and incomplete outputs separately.
Treat flags as investigation alerts, not proof of fraud. Review conflicting duplicate IDs
rather than blindly dropping all repeated IDs.
