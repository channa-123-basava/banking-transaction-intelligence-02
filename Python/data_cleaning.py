
from pathlib import Path
import pandas as pd

# ==========================================
# BANKING TRANSACTION INTELLIGENCE
# MEMBER 2 - DATA CLEANING AND VALIDATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "Data" / "Raw"
CLEAN_DIR = BASE_DIR / "Data" / "cleaned"
REJECTED_DIR = BASE_DIR / "Data" / "rejected"
REPORT_DIR = BASE_DIR / "reports"

for folder in [CLEAN_DIR, REJECTED_DIR, REPORT_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

# ==========================================
# 1. LOAD RAW DATA
# ==========================================

transactions = pd.read_csv(RAW_DIR / "transactions.csv")
accounts = pd.read_csv(RAW_DIR / "accounts.csv")

print("=" * 55)
print("BANKING TRANSACTION DATA CLEANING")
print("=" * 55)

original_count = len(transactions)

# ==========================================
# 2. SAVE AND REMOVE EXACT DUPLICATES
# ==========================================

duplicates = transactions[
    transactions.duplicated(keep="first")
].copy()

duplicates.to_csv(
    REJECTED_DIR / "duplicate_transactions.csv",
    index=False
)

transactions = transactions.drop_duplicates().copy()

print("\nOriginal records:", original_count)
print("Duplicate rows removed:", len(duplicates))
print("Remaining records:", len(transactions))

# ==========================================
# 3. STANDARDIZE TEXT COLUMNS
# ==========================================

text_columns = [
    "transaction_id",
    "account_id",
    "transaction_type",
    "transaction_mode",
    "merchant_name",
    "transaction_location",
    "transaction_status"
]

for col in text_columns:
    transactions[col] = (
        transactions[col].astype("string").str.strip()
    )

# ==========================================
# 4. VALIDATE DATE, TIME AND AMOUNT
# ==========================================

transactions["transaction_date"] = pd.to_datetime(
    transactions["transaction_date"],
    errors="coerce"
)

transactions["transaction_time"] = pd.to_datetime(
    transactions["transaction_time"],
    format="mixed",
    errors="coerce"
).dt.strftime("%H:%M:%S")

transactions["transaction_amount"] = pd.to_numeric(
    transactions["transaction_amount"],
    errors="coerce"
)

# ==========================================
# 5. STANDARDIZE CATEGORIES
# ==========================================

transactions["transaction_type"] = (
    transactions["transaction_type"].str.lower()
)

transactions["transaction_mode"] = (
    transactions["transaction_mode"].str.lower()
)

transactions["transaction_status"] = (
    transactions["transaction_status"].str.lower()
)

valid_types = ["debit", "credit"]
valid_modes = ["upi", "imps", "card", "neft", "atm"]
valid_statuses = ["success", "failed", "pending"]

# ==========================================
# 6. CHECK ACCOUNT REFERENCES
# ==========================================

accounts["account_id"] = (
    accounts["account_id"].astype("string").str.strip()
)

accounts["account_status"] = (
    accounts["account_status"].astype("string").str.strip().str.lower()
)

account_lookup = accounts[
    ["account_id", "account_status"]
].drop_duplicates(subset="account_id")

transactions = transactions.merge(
    account_lookup,
    on="account_id",
    how="left"
)

# ==========================================
# 7. IDENTIFY DATA QUALITY ISSUES
# ==========================================

incomplete = (
    transactions["transaction_id"].isna()
    | transactions["account_id"].isna()
    | transactions["transaction_date"].isna()
    | transactions["transaction_time"].isna()
    | transactions["transaction_amount"].isna()
    | transactions["transaction_type"].isna()
    | transactions["transaction_mode"].isna()
    | transactions["transaction_status"].isna()
)

invalid = (
    ~transactions["transaction_type"].isin(valid_types)
    | ~transactions["transaction_mode"].isin(valid_modes)
    | ~transactions["transaction_status"].isin(valid_statuses)
    | (transactions["transaction_amount"] <= 0)
    | transactions["account_status"].isna()
    | transactions["account_status"].isin(["inactive", "blocked"])
)

# Negative amounts and zero amounts are sent for review.
# Inactive and blocked accounts are also sent for review.

# ==========================================
# 8. CLASSIFY TRANSACTIONS
# ==========================================

transactions["rejection_reason"] = ""

conditions = [
    transactions["transaction_id"].isna(),
    transactions["account_id"].isna(),
    transactions["transaction_date"].isna(),
    transactions["transaction_time"].isna(),
    transactions["transaction_amount"].isna(),
    transactions["transaction_amount"].fillna(1).le(0),
    ~transactions["transaction_type"].isin(valid_types),
    ~transactions["transaction_mode"].isin(valid_modes),
    ~transactions["transaction_status"].isin(valid_statuses),
    transactions["account_status"].isna(),
    transactions["account_status"].isin(["inactive", "blocked"])
]

reasons = [
    "Missing transaction ID",
    "Missing account ID",
    "Invalid transaction date",
    "Invalid transaction time",
    "Missing or invalid amount",
    "Zero or negative amount - review",
    "Invalid transaction type",
    "Invalid transaction mode",
    "Invalid transaction status",
    "Unknown account ID",
    "Inactive or blocked account"
]

for condition, reason in zip(conditions, reasons):
    transactions.loc[
        condition & transactions["rejection_reason"].eq(""),
        "rejection_reason"
    ] = reason

incomplete_data = transactions[incomplete].copy()

rejected_data = transactions[
    ~incomplete & invalid
].copy()

clean_data = transactions[
    ~incomplete & ~invalid
].copy()

# ==========================================
# 9. SAVE OUTPUT FILES
# ==========================================

clean_data.to_csv(
    CLEAN_DIR / "clean_transactions.csv",
    index=False
)

incomplete_data.to_csv(
    REJECTED_DIR / "incomplete_transactions.csv",
    index=False
)

rejected_data.to_csv(
    REJECTED_DIR / "invalid_transactions.csv",
    index=False
)

# ==========================================
# 10. GENERATE SUMMARY REPORT
# ==========================================

summary = pd.DataFrame({
    "category": [
        "Original transactions",
        "Duplicate rows removed",
        "Transactions after deduplication",
        "Clean transactions",
        "Incomplete transactions",
        "Invalid transactions"
    ],
    "count": [
        original_count,
        len(duplicates),
        len(transactions),
        len(clean_data),
        len(incomplete_data),
        len(rejected_data)
    ]
})

summary.to_csv(
    REPORT_DIR / "cleaning_summary.csv",
    index=False
)

print("\n========== CLEANING SUMMARY ==========")
print(summary.to_string(index=False))

print("\nAll output files saved successfully!")
print("Cleaned folder:", CLEAN_DIR)
print("Rejected folder:", REJECTED_DIR)
print("Reports folder:", REPORT_DIR)
