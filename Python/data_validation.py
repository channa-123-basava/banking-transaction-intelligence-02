
from pathlib import Path
import pandas as pd

# ==========================================================
# BANKING TRANSACTION INTELLIGENCE
# MEMBER 2 - DATA VALIDATION AND REFERENTIAL INTEGRITY
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CLEAN_DIR = BASE_DIR / "Data" / "cleaned"
REJECTED_DIR = BASE_DIR / "Data" / "rejected"
REPORT_DIR = BASE_DIR / "reports"

REJECTED_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================================
# 1. LOAD CLEANED DATASETS
# ==========================================================

customers = pd.read_csv(CLEAN_DIR / "clean_customers.csv")
accounts = pd.read_csv(CLEAN_DIR / "clean_accounts.csv")
branches = pd.read_csv(CLEAN_DIR / "clean_branches.csv")
transactions = pd.read_csv(CLEAN_DIR / "clean_transactions.csv")

# Load rejected accounts to identify transactions linked
# to accounts rejected during master-data cleaning.

rejected_accounts_file = REJECTED_DIR / "invalid_accounts.csv"

if rejected_accounts_file.exists():
    rejected_accounts = pd.read_csv(rejected_accounts_file)
else:
    rejected_accounts = pd.DataFrame(columns=["account_id"])

print("=" * 70)
print("BANKING TRANSACTION INTELLIGENCE")
print("MEMBER 2 - DATA VALIDATION AND REFERENTIAL INTEGRITY")
print("=" * 70)


# ==========================================================
# 2. DUPLICATE ID VALIDATION
# ==========================================================

print("\n1. DUPLICATE ID VALIDATION")

duplicate_customers = customers[
    customers["customer_id"].duplicated(keep=False)
]

duplicate_accounts = accounts[
    accounts["account_id"].duplicated(keep=False)
]

duplicate_branches = branches[
    branches["branch_id"].duplicated(keep=False)
]

duplicate_transactions = transactions[
    transactions["transaction_id"].duplicated(keep=False)
]

print("Duplicate customer records:", len(duplicate_customers))
print("Duplicate account records:", len(duplicate_accounts))
print("Duplicate branch records:", len(duplicate_branches))
print("Duplicate transaction records:", len(duplicate_transactions))

if not duplicate_transactions.empty:
    print("\nDuplicate transaction details:")
    print(
        duplicate_transactions[
            ["transaction_id", "account_id",
             "transaction_date", "transaction_time",
             "transaction_amount"]
        ].to_string(index=False)
    )

    print("\nDuplicate transaction IDs:")
    print(
        duplicate_transactions["transaction_id"]
        .value_counts()
        .to_string()
    )


# ==========================================================
# 3. ACCOUNT - CUSTOMER VALIDATION
# ==========================================================

print("\n2. ACCOUNT-CUSTOMER VALIDATION")

invalid_customers = accounts[
    accounts["customer_id"].isna()
    | ~accounts["customer_id"].isin(customers["customer_id"])
]

print("Invalid customer references:", len(invalid_customers))


# ==========================================================
# 4. ACCOUNT - BRANCH VALIDATION
# ==========================================================

print("\n3. ACCOUNT-BRANCH VALIDATION")

invalid_branches = accounts[
    accounts["branch_name"].isna()
    | ~accounts["branch_name"].isin(branches["branch_name"])
]

print("Invalid branch references:", len(invalid_branches))


# ==========================================================
# 5. TRANSACTION - ACCOUNT VALIDATION
# ==========================================================

print("\n4. TRANSACTION-ACCOUNT VALIDATION")

invalid_accounts = transactions[
    transactions["account_id"].isna()
    | ~transactions["account_id"].isin(accounts["account_id"])
]

print("Transactions with invalid account references:",
      len(invalid_accounts))

if not invalid_accounts.empty:
    print("\nInvalid transaction account records:")
    print(invalid_accounts.to_string(index=False))


# ==========================================================
# 6. IDENTIFY TRANSACTIONS LINKED TO REJECTED ACCOUNTS
# ==========================================================

print("\n5. REJECTED ACCOUNT TRANSACTION INVESTIGATION")

rejected_account_ids = rejected_accounts["account_id"].dropna()

transactions_rejected_accounts = transactions[
    transactions["account_id"].isin(rejected_account_ids)
]

print(
    "Transactions linked to rejected accounts:",
    len(transactions_rejected_accounts)
)

if not transactions_rejected_accounts.empty:
    print("\nRejected account transaction details:")
    print(
        transactions_rejected_accounts[
            ["transaction_id", "account_id",
             "transaction_date", "transaction_amount",
             "transaction_status"]
        ].to_string(index=False)
    )


# ==========================================================
# 7. TRANSACTION AMOUNT VALIDATION
# ==========================================================

print("\n6. TRANSACTION AMOUNT VALIDATION")

transactions["transaction_amount"] = pd.to_numeric(
    transactions["transaction_amount"],
    errors="coerce"
)

invalid_amounts = transactions[
    transactions["transaction_amount"].isna()
    | (transactions["transaction_amount"] <= 0)
]

print("Invalid transaction amounts:", len(invalid_amounts))


# ==========================================================
# 8. TRANSACTION DATE VALIDATION
# ==========================================================

print("\n7. TRANSACTION DATE VALIDATION")

transactions["transaction_date"] = pd.to_datetime(
    transactions["transaction_date"],
    errors="coerce"
)

invalid_dates = transactions[
    transactions["transaction_date"].isna()
]

print("Invalid transaction dates:", len(invalid_dates))


# ==========================================================
# 9. TRANSACTION TIME VALIDATION
# ==========================================================

print("\n8. TRANSACTION TIME VALIDATION")

parsed_times = pd.to_datetime(
    transactions["transaction_time"].astype("string"),
    format="mixed",
    errors="coerce"
)

invalid_times = transactions[parsed_times.isna()]

print("Invalid transaction times:", len(invalid_times))


# ==========================================================
# 10. TRANSACTION TYPE VALIDATION
# ==========================================================

print("\n9. TRANSACTION TYPE VALIDATION")

valid_transaction_types = ["debit", "credit"]

invalid_types = transactions[
    ~transactions["transaction_type"]
    .astype("string")
    .str.strip()
    .str.lower()
    .isin(valid_transaction_types)
]

print("Invalid transaction types:", len(invalid_types))


# ==========================================================
# 11. TRANSACTION STATUS VALIDATION
# ==========================================================

print("\n10. TRANSACTION STATUS VALIDATION")

valid_statuses = ["success", "failed", "pending"]

invalid_statuses = transactions[
    ~transactions["transaction_status"]
    .astype("string")
    .str.strip()
    .str.lower()
    .isin(valid_statuses)
]

print("Invalid transaction statuses:", len(invalid_statuses))


# ==========================================================
# 12. TRANSACTION MODE VALIDATION
# ==========================================================

print("\n11. TRANSACTION MODE VALIDATION")

valid_modes = ["upi", "atm", "neft", "imps", "card"]

invalid_modes = transactions[
    ~transactions["transaction_mode"]
    .astype("string")
    .str.strip()
    .str.lower()
    .isin(valid_modes)
]

print("Invalid transaction modes:", len(invalid_modes))


# ==========================================================
# 13. SAVE INVESTIGATION RECORDS
# ==========================================================

investigation_files = {
    "validation_duplicate_transactions.csv":
        duplicate_transactions,

    "validation_invalid_account_references.csv":
        invalid_accounts,

    "validation_transactions_of_rejected_accounts.csv":
        transactions_rejected_accounts,

    "validation_invalid_amounts.csv":
        invalid_amounts,

    "validation_invalid_dates.csv":
        invalid_dates,

    "validation_invalid_times.csv":
        invalid_times,

    "validation_invalid_types.csv":
        invalid_types,

    "validation_invalid_statuses.csv":
        invalid_statuses,

    "validation_invalid_modes.csv":
        invalid_modes
}

for filename, dataframe in investigation_files.items():
    dataframe.to_csv(REJECTED_DIR / filename, index=False)


# ==========================================================
# 14. GENERATE DATA VALIDATION REPORT
# ==========================================================

summary = pd.DataFrame({
    "Validation": [
        "Duplicate customer records",
        "Duplicate account records",
        "Duplicate branch records",
        "Duplicate transaction records",
        "Invalid customer references",
        "Invalid branch references",
        "Invalid transaction account references",
        "Transactions linked to rejected accounts",
        "Invalid transaction amounts",
        "Invalid transaction dates",
        "Invalid transaction times",
        "Invalid transaction types",
        "Invalid transaction statuses",
        "Invalid transaction modes"
    ],

    "Issue Count": [
        len(duplicate_customers),
        len(duplicate_accounts),
        len(duplicate_branches),
        len(duplicate_transactions),
        len(invalid_customers),
        len(invalid_branches),
        len(invalid_accounts),
        len(transactions_rejected_accounts),
        len(invalid_amounts),
        len(invalid_dates),
        len(invalid_times),
        len(invalid_types),
        len(invalid_statuses),
        len(invalid_modes)
    ]
})

summary.to_csv(
    REPORT_DIR / "data_validation_report.csv",
    index=False
)


# ==========================================================
# 15. FINAL OUTPUT
# ==========================================================

print("\n" + "=" * 70)
print("FINAL DATA VALIDATION SUMMARY")
print("=" * 70)

print(summary.to_string(index=False))

print("\nValidation report saved:")
print(REPORT_DIR / "data_validation_report.csv")

print("\nInvestigation records saved in:")
print(REJECTED_DIR)

print("\n" + "=" * 70)
print("DATA VALIDATION COMPLETED SUCCESSFULLY")
print("=" * 70)
