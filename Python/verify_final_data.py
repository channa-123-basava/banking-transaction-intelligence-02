
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

CLEAN_DIR = BASE_DIR / "Data" / "cleaned"
REJECTED_DIR = BASE_DIR / "Data" / "rejected"

transactions = pd.read_csv(
    CLEAN_DIR / "final_transactions.csv"
)

accounts = pd.read_csv(
    CLEAN_DIR / "clean_accounts.csv"
)

customers = pd.read_csv(
    CLEAN_DIR / "clean_customers.csv"
)

quarantine = pd.read_csv(
    REJECTED_DIR / "quarantined_transactions.csv"
)

print("=" * 60)
print("FINAL CSV VERIFICATION")
print("=" * 60)

# 1. Record counts
print("\n1. RECORD COUNTS")
print("Final transactions:", len(transactions))
print("Clean accounts:", len(accounts))
print("Clean customers:", len(customers))
print("Quarantined transactions:", len(quarantine))

# 2. Unique transaction IDs
duplicate_ids = transactions[
    transactions["transaction_id"].duplicated(keep=False)
]

print("\n2. TRANSACTION ID CHECK")
print("Duplicate transaction IDs:", len(duplicate_ids))

# 3. Account references
valid_account_ids = set(accounts["account_id"].astype(str))

invalid_references = transactions[
    ~transactions["account_id"].astype(str).isin(valid_account_ids)
]

print("\n3. ACCOUNT REFERENCE CHECK")
print("Invalid account references:", len(invalid_references))

# 4. Quarantine count
print("\n4. QUARANTINE CHECK")
print("Quarantined rows:", len(quarantine))

# 5. Final result
checks = {
    "Expected transaction count": len(transactions) == 1258,
    "Unique transaction IDs": duplicate_ids.empty,
    "Valid account references": invalid_references.empty,
    "Expected quarantine count": len(quarantine) == 3,
    "Expected account count": len(accounts) == 418,
    "Expected customer count": len(customers) == 320
}

print("\n" + "=" * 60)
print("VERIFICATION RESULTS")
print("=" * 60)

for check, passed in checks.items():
    print(f"{check}: {'PASS' if passed else 'FAIL'}")

if all(checks.values()):
    print("\nALL CHECKS PASSED!")
else:
    print("\nSOME CHECKS FAILED. REVIEW THE OUTPUT.")

print("=" * 60)
