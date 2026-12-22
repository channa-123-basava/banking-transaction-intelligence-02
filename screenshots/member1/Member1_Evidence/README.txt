Member 1 Evidence Collection
Project: Banking Transaction Intelligence
Owner: Mohammad Siddiq Shaik
Branch: day02/siddiq

Screenshots are preserved in screenshots/ and indexed in evidence_log.csv.
S01-S04 document repository/workspace setup and branch/folder structure.
S05 documents the master-data inspection script open in Antigravity IDE. It is provisional: syntax-check and runtime/data-availability evidence are still pending.

Do not treat a screenshot of code alone as proof that code executed successfully. Each milestone should include the relevant terminal output and generated artifacts.

S06 documents a PowerShell command-invocation error: the Python script was typed as a bare command. This is a usage error, not evidence of a Python syntax failure. Correct invocation and visible compile/runtime results are still required.

S07a-S07b document the M1-01 runtime execution. The inspector detected all three missing master CSV inputs and listed the three generated report files. These reports represent the missing-input scenario only; actual data profiling and cleaning are pending upload of the bank-provided CSV datasets.

S08a-S08b document Member 1 pytest execution and visible passing test progress. S09b provides the explicit final summary: 24 passed, 1 warning. The same screenshot verifies the current branch day02/siddiq, tracking origin/day02/siddiq, with the new project directories still untracked before staging and committing.

S09a records an incorrect command-entry attempt during Git verification. The output does show day02/siddiq tracking origin/day02/siddiq, with expected untracked project directories. Because commands were concatenated and Git printed usage help, this is troubleshooting evidence only; rerun the test summary and Git commands one at a time for final verification.

S09b documents the final manual verification checkpoint: 24 automated tests passed with one warning; current branch is day02/siddiq and tracks origin/day02/siddiq. The project directories are untracked, as expected before the planned Git staging/commit step. Actual bank CSV datasets are still absent, so real-data cleaning remains pending.

S10 documents the latest final Member 1 automated test summary: 27 passed, 1 warning in 3.83 seconds. The warning is a PytestRemovedIn10Warning emitted by the installed AnyIO pytest plugin due to the CallSpec2 alias. This is the latest test count and supersedes the earlier 24-test result in S09b. Real-data cleaning is still pending the bank-provided customer_master.csv, account_master.csv, and branch_master.csv.
