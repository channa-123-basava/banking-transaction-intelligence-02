
from pathlib import Path
import pandas as pd

# Project location
BASE_DIR = Path(__file__).resolve().parent.parent

# Raw data folder
RAW_DIR = BASE_DIR / "Data" / "Raw"

# List of datasets
files = {
    "Customers": "customers.csv",
    "Accounts": "accounts.csv",
    "Branches": "branches.csv",
    "Transactions": "transactions.csv"
}

print("=" * 60)
print("BANKING TRANSACTION INTELLIGENCE")
print("MEMBER 2 - DATA EXPLORATION")
print("=" * 60)

# Explore each dataset
for name, filename in files.items():

    print("\n" + "=" * 60)
    print(f"DATASET: {name}")
    print("=" * 60)

    file_path = RAW_DIR / filename

    # Read CSV file
    df = pd.read_csv(file_path)

    # Total records
    print("\nTotal records:", len(df))

    # Total columns
    print("Total columns:", len(df.columns))

    # Column names
    print("\nColumn names:")
    print(df.columns.tolist())

    # First five records
    print("\nFirst five records:")
    print(df.head())

    # Missing values
    print("\nMissing values:")
    print(df.isnull().sum())

    # Duplicate rows
    print("\nDuplicate rows:", df.duplicated().sum())

print("\n" + "=" * 60)
print("DATA EXPLORATION COMPLETED SUCCESSFULLY!")
print("=" * 60)
