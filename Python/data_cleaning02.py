
from pathlib import Path
import pandas as pd

# =====================================================
# PROJECT PATHS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "Data" / "Raw"
CLEAN_DIR = BASE_DIR / "Data" / "cleaned"
REJECTED_DIR = BASE_DIR / "Data" / "rejected"
REPORT_DIR = BASE_DIR / "reports"

for folder in [CLEAN_DIR, REJECTED_DIR, REPORT_DIR]:
    folder.mkdir(parents=True, exist_ok=True)


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def load_csv(filename, string_columns=None):

    path = RAW_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    dtype = {}

    if string_columns:
        dtype = {col: "string" for col in string_columns}

    df = pd.read_csv(path, dtype=dtype)

    df.columns = df.columns.str.strip()

    for col in df.columns:
        if (
            pd.api.types.is_object_dtype(df[col])
            or isinstance(df[col].dtype, pd.StringDtype)
        ):
            df[col] = (
                df[col]
                .astype("string")
                .str.strip()
                .replace("", pd.NA)
            )

    return df


def normalize_id(series):
    return series.astype("string").str.strip().str.upper()


def save_rejected(df, filename):
    # Always create the file, even if there are no rejected records.
    df.to_csv(REJECTED_DIR / filename, index=False)


# =====================================================
# START
# =====================================================

print("=" * 65)
print("BANKING TRANSACTION INTELLIGENCE")
print("MEMBER 2 - ADVANCED DATA CLEANING AND VALIDATION")
print("=" * 65)

# =====================================================
# STEP 1: BRANCH CLEANING
# =====================================================

print("\nSTEP 1: BRANCH CLEANING")

branches = load_csv(
    "branches.csv",
    ["branch_id", "branch_name", "city", "state", "branch_manager"]
)

branch_original = len(branches)

branches["branch_id"] = normalize_id(branches["branch_id"])

for col in ["branch_name", "city", "state", "branch_manager"]:
    branches[col] = branches[col].str.title()

branch_duplicate = branches.duplicated(
    subset=["branch_id"], keep="first"
)

branch_duplicate_data = branches[branch_duplicate].copy()
branch_duplicate_data["rejection_reason"] = "Duplicate branch_id"

save_rejected(branch_duplicate_data, "duplicate_branches.csv")

branches = branches[~branch_duplicate].copy()

branch_required = ["branch_id", "branch_name", "city", "state"]

branch_missing = branches[branch_required].isna().any(axis=1)

branch_missing_data = branches[branch_missing].copy()
branch_missing_data["rejection_reason"] = (
    "Missing required branch information"
)

save_rejected(branch_missing_data, "incomplete_branches.csv")

branches_clean = branches[~branch_missing].copy()

branches_clean.to_csv(
    CLEAN_DIR / "clean_branches.csv",
    index=False
)

valid_branch_names = set(
    branches_clean["branch_name"].dropna()
)

print("Original records:", branch_original)
print("Duplicate IDs:", int(branch_duplicate.sum()))
print("Incomplete records:", int(branch_missing.sum()))
print("Clean branches:", len(branches_clean))


# =====================================================
# STEP 2: CUSTOMER CLEANING
# =====================================================

print("\nSTEP 2: CUSTOMER CLEANING")

customers = load_csv(
    "customers.csv",
    [
        "customer_id",
        "customer_name",
        "email",
        "phone_number",
        "city",
        "state"
    ]
)

customer_original = len(customers)

customers["customer_id"] = normalize_id(customers["customer_id"])

customers["customer_name"] = customers["customer_name"].str.title()
customers["city"] = customers["city"].str.title()
customers["state"] = customers["state"].str.title()

# Email standardization
customers["email"] = customers["email"].str.lower()

# Phone standardization
customers["phone_number"] = (
    customers["phone_number"]
    .astype("string")
    .str.replace(r"[\s\-()]", "", regex=True)
)

# Duplicate customer IDs
customer_duplicate = customers.duplicated(
    subset=["customer_id"], keep="first"
)

customer_duplicate_data = customers[customer_duplicate].copy()
customer_duplicate_data["rejection_reason"] = "Duplicate customer_id"

save_rejected(customer_duplicate_data, "duplicate_customers.csv")

customers = customers[~customer_duplicate].copy()

# Required fields
customer_required = [
    "customer_id",
    "customer_name",
    "city",
    "state",
    "registration_date"
]

customer_missing = customers[customer_required].isna().any(axis=1)

customer_missing_data = customers[customer_missing].copy()
customer_missing_data["rejection_reason"] = (
    "Missing required customer information"
)

save_rejected(customer_missing_data, "incomplete_customers.csv")

# Date validation
customers["registration_date"] = pd.to_datetime(
    customers["registration_date"],
    errors="coerce"
)

customer_invalid_date = customers["registration_date"].isna()

# Email validation - missing email is allowed
email_present = customers["email"].notna()

email_valid = customers["email"].str.match(
    r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    na=False
)

customer_invalid_email = email_present & ~email_valid

# Phone validation - missing phone is allowed
phone_present = customers["phone_number"].notna()

phone_valid = customers["phone_number"].str.match(
    r"^\+?\d{7,15}$",
    na=False
)

customer_invalid_phone = phone_present & ~phone_valid

customer_invalid = (
    customer_invalid_date
    | customer_invalid_email
    | customer_invalid_phone
)

customer_invalid_data = customers[customer_invalid].copy()
customer_invalid_data["rejection_reason"] = (
    "Invalid registration date, email or phone"
)

save_rejected(customer_invalid_data, "invalid_customers.csv")

customers_clean = customers[
    ~customer_missing & ~customer_invalid
].copy()

customers_clean["registration_date"] = (
    customers_clean["registration_date"].dt.strftime("%Y-%m-%d")
)

customers_clean.to_csv(
    CLEAN_DIR / "clean_customers.csv",
    index=False
)

valid_customer_ids = set(
    customers_clean["customer_id"].dropna()
)

print("Original records:", customer_original)
print("Duplicate IDs:", int(customer_duplicate.sum()))
print("Incomplete records:", int(customer_missing.sum()))
print("Invalid records:", int(customer_invalid.sum()))
print("Clean customers:", len(customers_clean))


# =====================================================
# STEP 3: ACCOUNT CLEANING
# =====================================================

print("\nSTEP 3: ACCOUNT CLEANING")

accounts = load_csv(
    "accounts.csv",
    [
        "account_id",
        "customer_id",
        "account_type",
        "branch_name",
        "account_status"
    ]
)

account_original = len(accounts)

accounts["account_id"] = normalize_id(accounts["account_id"])
accounts["customer_id"] = normalize_id(accounts["customer_id"])

accounts["account_type"] = accounts["account_type"].str.lower()
accounts["account_status"] = accounts["account_status"].str.lower()
accounts["branch_name"] = accounts["branch_name"].str.title()

# Duplicate account IDs
account_duplicate = accounts.duplicated(
    subset=["account_id"], keep="first"
)

account_duplicate_data = accounts[account_duplicate].copy()
account_duplicate_data["rejection_reason"] = "Duplicate account_id"

save_rejected(account_duplicate_data, "duplicate_accounts.csv")

accounts = accounts[~account_duplicate].copy()

# Required fields
account_required = [
    "account_id",
    "customer_id",
    "account_type",
    "branch_name",
    "account_open_date",
    "account_status",
    "available_balance"
]

account_missing = accounts[account_required].isna().any(axis=1)

account_missing_data = accounts[account_missing].copy()
account_missing_data["rejection_reason"] = (
    "Missing required account information"
)

save_rejected(account_missing_data, "incomplete_accounts.csv")

# Date validation
accounts["account_open_date"] = pd.to_datetime(
    accounts["account_open_date"],
    errors="coerce"
)

account_invalid_date = accounts["account_open_date"].isna()

# Numeric validation
accounts["available_balance"] = pd.to_numeric(
    accounts["available_balance"],
    errors="coerce"
)

# IMPORTANT:
# Negative available balances are allowed.
# Only missing or non-numeric balances are rejected.
account_invalid_balance = accounts["available_balance"].isna()

# Account status validation
valid_statuses = ["active", "inactive", "blocked"]

account_invalid_status = ~accounts["account_status"].isin(
    valid_statuses
)

# Customer relationship validation
account_invalid_customer = ~accounts["customer_id"].isin(
    valid_customer_ids
)

# Branch relationship validation
account_invalid_branch = ~accounts["branch_name"].isin(
    valid_branch_names
)

account_invalid = (
    account_invalid_date
    | account_invalid_balance
    | account_invalid_status
    | account_invalid_customer
    | account_invalid_branch
)

account_invalid_data = accounts[account_invalid].copy()

account_invalid_data["rejection_reason"] = (
    "Invalid date, balance, status or customer/branch relationship"
)

save_rejected(account_invalid_data, "invalid_accounts.csv")

accounts_clean = accounts[
    ~account_missing & ~account_invalid
].copy()

accounts_clean["account_open_date"] = (
    accounts_clean["account_open_date"].dt.strftime("%Y-%m-%d")
)

accounts_clean.to_csv(
    CLEAN_DIR / "clean_accounts.csv",
    index=False
)

print("Original records:", account_original)
print("Duplicate IDs:", int(account_duplicate.sum()))
print("Incomplete records:", int(account_missing.sum()))
print("Invalid records:", int(account_invalid.sum()))
print("Clean accounts:", len(accounts_clean))


# =====================================================
# STEP 4: CLEANING SUMMARY
# =====================================================

summary = [
    {
        "Dataset": "Branches",
        "Original Records": branch_original,
        "Duplicate IDs": int(branch_duplicate.sum()),
        "Incomplete Records": int(branch_missing.sum()),
        "Invalid Records": 0,
        "Clean Records": len(branches_clean)
    },
    {
        "Dataset": "Customers",
        "Original Records": customer_original,
        "Duplicate IDs": int(customer_duplicate.sum()),
        "Incomplete Records": int(customer_missing.sum()),
        "Invalid Records": int(customer_invalid.sum()),
        "Clean Records": len(customers_clean)
    },
    {
        "Dataset": "Accounts",
        "Original Records": account_original,
        "Duplicate IDs": int(account_duplicate.sum()),
        "Incomplete Records": int(account_missing.sum()),
        "Invalid Records": int(account_invalid.sum()),
        "Clean Records": len(accounts_clean)
    }
]

summary_df = pd.DataFrame(summary)

summary_path = REPORT_DIR / "advanced_cleaning_summary.csv"

summary_df.to_csv(summary_path, index=False)

print("\n" + "=" * 65)
print("FINAL CLEANING SUMMARY")
print("=" * 65)

print(summary_df.to_string(index=False))

print("\nCleaned datasets saved in:", CLEAN_DIR)
print("Rejected datasets saved in:", REJECTED_DIR)
print("Summary report saved in:", summary_path)

print("\n" + "=" * 65)
print("MASTER DATA CLEANING COMPLETED SUCCESSFULLY!")
print("=" * 65)
