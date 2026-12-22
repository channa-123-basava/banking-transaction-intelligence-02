USE Banking_Transaction_System;

CREATE INDEX idx_account_datetime ON Transactions(account_id,transaction_date,transaction_time);
CREATE INDEX idx_transaction_date ON Transactions(transaction_date);
SHOW INDEX FROM Transactions;
