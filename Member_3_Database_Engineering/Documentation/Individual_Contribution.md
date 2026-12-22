# Channabasava | Member 3 · Database engineering
I created four related tables in MySQL Workbench and loaded the cleaned datasets supplied by the data engineering team. After a bulk script produced error 1064, I used individual table inserts in dependency order. I checked totals and tested for duplicate IDs, unresolved references and invalid amounts. I created and verified indexes for date and account activity.

I ran account, customer, branch, payment and trend investigations in MySQL. I used a left join to include accounts without transactions and compared consecutive months to identify growth. The report distinguishes the original Workbench run from the revised reference results. The public scripts read team CSVs to avoid embedding customer details in source code.
