USE Banking_Transaction_System;

SELECT 'Customers' AS table_name, COUNT(*) AS total_records FROM Customers
UNION ALL SELECT 'Branches', COUNT(*) FROM Branches
UNION ALL SELECT 'Accounts', COUNT(*) FROM Accounts
UNION ALL SELECT 'Transactions', COUNT(*) FROM Transactions;
SELECT transaction_status, COUNT(*) AS attempts FROM Transactions GROUP BY transaction_status;
SELECT transaction_type,SUM(transaction_amount) AS posted_amount FROM Transactions WHERE transaction_status='success' GROUP BY transaction_type;
