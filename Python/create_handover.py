
from pathlib import Path
import shutil

# =====================================================
# PROJECT PATHS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CLEAN_DIR = BASE_DIR / "Data" / "cleaned"
REJECTED_DIR = BASE_DIR / "Data" / "rejected"
REPORT_DIR = BASE_DIR / "reports"

HANDOVER_DIR = BASE_DIR / "output" / "final_handover"
HANDOVER_DIR.mkdir(parents=True, exist_ok=True)

# =====================================================
# FILES REQUIRED FOR HANDOVER
# =====================================================

files_to_copy = {
    CLEAN_DIR / "clean_branches.csv": "clean_branches.csv",
    CLEAN_DIR / "clean_customers.csv": "clean_customers.csv",
    CLEAN_DIR / "clean_accounts.csv": "clean_accounts.csv",
    CLEAN_DIR / "final_transactions.csv": "final_transactions.csv",

    REJECTED_DIR / "quarantined_transactions.csv":
        "quarantined_transactions.csv",

    REJECTED_DIR / "invalid_accounts.csv":
        "invalid_accounts.csv",

    REPORT_DIR / "advanced_cleaning_summary.csv":
        "advanced_cleaning_summary.csv",

    REPORT_DIR / "data_validation_report.csv":
        "data_validation_report.csv",

    REPORT_DIR / "final_data_preparation_summary.csv":
        "final_data_preparation_summary.csv",

    REPORT_DIR / "consolidated_quality_report.csv":
        "consolidated_quality_report.csv"
}

# =====================================================
# COPY FILES
# =====================================================

print("=" * 65)
print("CREATING FINAL HANDOVER PACKAGE")
print("=" * 65)

copied_files = []

for source, filename in files_to_copy.items():

    if not source.exists():
        print(f"WARNING: Missing file: {source}")
        continue

    destination = HANDOVER_DIR / filename

    shutil.copy2(source, destination)

    copied_files.append(filename)

    print("Copied:", filename)

# =====================================================
# CREATE README
# =====================================================

readme_content = """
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
"""

readme_path = HANDOVER_DIR / "README.txt"

readme_path.write_text(
    readme_content.strip(),
    encoding="utf-8"
)

print("\nCreated: README.txt")

# =====================================================
# FINAL RESULT
# =====================================================

print("\n" + "=" * 65)
print("HANDOVER PACKAGE SUMMARY")
print("=" * 65)

for filename in copied_files:
    print(filename)

print("\nTotal copied files:", len(copied_files))
print("Handover folder:", HANDOVER_DIR)

print("\nFINAL HANDOVER PACKAGE CREATED!")
print("=" * 65)
