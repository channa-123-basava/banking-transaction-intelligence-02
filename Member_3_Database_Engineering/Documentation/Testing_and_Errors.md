# Test results and issue log
The earlier MySQL run loaded 320 customers, 12 branches, 417 accounts and 1,252 transactions. Five integrity checks returned zero errors. SHOW INDEX confirmed the primary key, account/date/time index and date index. Screenshots 02–04 show that earlier run.

The initial batch scripts raised error 1064. Separate insert statements succeeded and the counts were checked. The Python export could not authenticate. Equivalent SQL was evaluated independently in SQLite.

The revised team handover at d713520 adds one account and six transactions. Comparing by key showed no other changed values after normalizing category case. Of 1,261 initial attempts, two conflicting rows and one unresolved reference remain outside the accepted set. The updated counts are 418 accounts and 1,258 transactions. There are 1,116 successes, 108 failures and 34 pending. Reference tests found zero duplicates, missing account/customer/branch links or nonpositive amounts. Q01, Q05, Q06, Q10, Q11 and Q12 all reconcile to 1,258.

## MySQL verification on 22 December 2026
After the incremental update, [table counts](../Screenshots/05_Final_Table_Counts.png) matched the handover with 320 customers, 12 branches, 418 accounts and 1,258 transaction attempts. [All five integrity checks](../Screenshots/06_Final_Integrity_Checks.png) returned zero errors.

[Workbench reported 16 successful statements](../Screenshots/07_SQL_Execution_Success.png) in 5.554 seconds for the database selection and 15 local investigations. Q01 returned 418 accounts. Execution success alone does not establish that every output matches the reference results. A fresh import using the public CSV loaders remains untested.
