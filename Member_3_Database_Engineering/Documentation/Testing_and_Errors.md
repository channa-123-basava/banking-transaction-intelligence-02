# Test results and issue log
The earlier MySQL run loaded 320 customers, 12 branches, 417 accounts and 1,252 transactions. Five integrity checks returned zero errors. SHOW INDEX confirmed the primary key, account/date/time index and date index. The screenshots show that earlier run.

The initial batch scripts raised error 1064. Separate insert statements succeeded and the counts were checked. The Python export could not authenticate. Equivalent SQL was evaluated independently in SQLite.

The revised team handover at d713520 adds one account and six transactions. Comparing by key showed no other changed values after normalizing category case. Of 1,261 initial attempts, two conflicting rows and one unresolved reference remain outside the accepted set. The updated counts are 418 accounts and 1,258 transactions. There are 1,116 successes, 108 failures and 34 pending. Reference tests found zero duplicates, missing account/customer/branch links or nonpositive amounts. Q01, Q05, Q06, Q10, Q11 and Q12 all reconcile to 1,258. MySQL verification of the updated batch and CSV loading scripts remains pending.
