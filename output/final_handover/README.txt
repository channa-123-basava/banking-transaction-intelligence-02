BANKING TRANSACTION INTELLIGENCE
FINAL DATA HANDOVER
MEMBER 2 - DATA CLEANING AND ETL

========================================
CLEANED MASTER DATA
========================================

clean_branches.csv
Records: 12

clean_customers.csv
Records: 320

clean_accounts.csv
Records: 418

========================================
FINAL TRANSACTION DATA
========================================

final_transactions.csv
Records: 1,258

These transactions passed the current data validation
and account-reference checks.

========================================
QUARANTINED DATA
========================================

quarantined_transactions.csv
Records: 3

Contains:
- Two TXN000009 rows with conflicting amounts.
- One TXN001418 row linked to rejected account ACC00011.

These records must not be loaded into the final
transaction table until investigated and resolved.

========================================
IMPORTANT DATA NOTES
========================================

1. Missing customer email and phone values are retained.
   Load these as SQL NULL, not as invented values.

2. Negative available account balances are retained.
   The project instructions do not explicitly prohibit them.

3. ACC00011 is excluded because its customer reference
   CUST9999 does not exist in the cleaned customer data.

4. ACC00021 is excluded because its branch name
   does not match the cleaned branch master.

5. Do not delete or overwrite quarantined records.

========================================
VALIDATION
========================================

Final transaction count: 1,258
Clean account count: 418
Clean customer count: 320
Clean branch count: 12
Quarantined transaction count: 3

All six checks in verify_final_data.py passed.

Prepared by:
Member 2 - Transaction Cleaning and ETL Pipeline