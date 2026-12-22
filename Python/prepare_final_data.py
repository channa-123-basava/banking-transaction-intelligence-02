
from pathlib import Path
import pandas as pd

# =====================================================
# PROJECT PATHS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CLEAN_DIR = BASE_DIR / "Data" / "cleaned"
REJECTED_DIR = BASE_DIR / "Data" / "rejected"
REPORT_DIR = BASE_DIR / "reports"

REJECTED_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

TRANSACTION_FILE = CLEAN_DIR / "clean_transactions.csv"
ACCOUNT_FILE = CLEAN_DIR / "clean_accounts.csv"

FINAL_FILE = CLEAN_DIR / "final_transactions.csv"
QUARANTINE_FILE = REJECTED_DIR / "quarantined_transactions.csv"
SUMMARY_FILE = REPORT_DIR / "final_data_preparation_summary.csv"


# =====================================================
# LOAD DATA
# =====================================================

print("=" * 65)
print("FINAL TRANSACTION DATA PREPARATION")
print("=" * 65)

if not TRANSACTION_FILE.exists():
    raise FileNotFoundError(
        f"Transaction file not found: {TRANSACTION_FILE}"
    )

if not ACCOUNT_FILE.exists():
    raise FileNotFoundError(
        f"Account file not found: {ACCOUNT_FILE}"
    )

transactions = pd.read_csv(
    TRANSACTION_FILE,
    dtype={
        "transaction_id": "string",
        "account_id": "string"
    }
)

accounts = pd.read_csv(
    ACCOUNT_FILE,
    dtype={
        "account_id": "string"
    }
)

# Standardize IDs for comparison
transactions["transaction_id"] = (
    transactions["transaction_id"].str.strip().str.upper()
)

transactions["account_id"] = (
    transactions["account_id"].str.strip().str.upper()
)

accounts["account_id"] = (
    accounts["account_id"].str.strip().str.upper()
)

original_count = len(transactions)


# =====================================================
# CHECK 1: DUPLICATE TRANSACTION IDs
# =====================================================

print("\n1. CHECKING DUPLICATE TRANSACTION IDs")

duplicate_mask = transactions["transaction_id"].duplicated(
    keep=False
)

duplicate_count = int(duplicate_mask.sum())

print("Duplicate transaction rows:", duplicate_count)


# =====================================================
# CHECK 2: INVALID ACCOUNT REFERENCES
# =====================================================

print("\n2. CHECKING ACCOUNT REFERENCES")

valid_account_ids = set(accounts["account_id"].dropna())

invalid_account_mask = (
    transactions["account_id"].isna()
    | ~transactions["account_id"].isin(valid_account_ids)
)

invalid_account_count = int(invalid_account_mask.sum())

print("Transactions with invalid account references:",
      invalid_account_count)


# =====================================================
# CHECK 3: QUARANTINE REASONS
# =====================================================

print("\n3. PREPARING QUARANTINE RECORDS")

transactions["rejection_reason"] = ""

transactions.loc[
    duplicate_mask, "rejection_reason"
] = "Duplicate transaction ID - requires investigation"

transactions.loc[
    invalid_account_mask, "rejection_reason"
] = transactions.loc[
    invalid_account_mask, "rejection_reason"
].apply(
    lambda reason: (
        reason + "; Invalid account reference"
        if reason else "Invalid account reference"
    )
)

# A record is quarantined if either condition is true
quarantine_mask = duplicate_mask | invalid_account_mask

quarantined = transactions[quarantine_mask].copy()

final_transactions = transactions[~quarantine_mask].copy()

# Remove investigation-only column from final transactions
final_transactions = final_transactions.drop(
    columns=["rejection_reason"]
)


# =====================================================
# SAVE FINAL DATASETS
# =====================================================

final_transactions.to_csv(FINAL_FILE, index=False)

quarantined.to_csv(QUARANTINE_FILE, index=False)


# =====================================================
# FINAL SUMMARY
# =====================================================

summary = pd.DataFrame([
    {
        "Category": "Original cleaned transactions",
        "Record Count": original_count
    },
    {
        "Category": "Duplicate transaction rows",
        "Record Count": duplicate_count
    },
    {
        "Category": "Invalid account reference rows",
        "Record Count": invalid_account_count
    },
    {
        "Category": "Total quarantined rows",
        "Record Count": len(quarantined)
    },
    {
        "Category": "Final transactions ready for MySQL",
        "Record Count": len(final_transactions)
    }
])

summary.to_csv(SUMMARY_FILE, index=False)


# =====================================================
# VERIFY OUTPUT
# =====================================================

print("\n" + "=" * 65)
print("FINAL DATA PREPARATION SUMMARY")
print("=" * 65)

print(summary.to_string(index=False))

print("\nFinal transaction file:")
print(FINAL_FILE)

print("\nQuarantine file:")
print(QUARANTINE_FILE)

print("\nSummary report:")
print(SUMMARY_FILE)

print("\n" + "=" * 65)
print("FINAL DATA PREPARATION COMPLETED")
print("=" * 65)
