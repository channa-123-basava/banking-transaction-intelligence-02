
from pathlib import Path
import pandas as pd

# Locate the data folder relative to this Python file
DATA_DIR = (
    Path(__file__).resolve().parent.parent
    / "output"
    / "final_handover"
)


def load_data():
    """Load the final cleaned banking datasets."""

    transactions = pd.read_csv(DATA_DIR / "final_transactions.csv")
    accounts = pd.read_csv(DATA_DIR / "clean_accounts.csv")
    customers = pd.read_csv(DATA_DIR / "clean_customers.csv")
    branches = pd.read_csv(DATA_DIR / "clean_branches.csv")

    # Combine transaction date and time
    transactions["transaction_datetime"] = pd.to_datetime(
        transactions["transaction_date"] + " " +
        transactions["transaction_time"],
        errors="raise"
    )

    print("Datasets loaded successfully!")

    print(f"Total transactions : {len(transactions)}")
    print(f"Total accounts     : {len(accounts)}")
    print(f"Total customers    : {len(customers)}")
    print(f"Total branches     : {len(branches)}")

    return transactions, accounts, customers, branches


if __name__ == "__main__":
    transactions, accounts, customers, branches = load_data()

    print("\nTransaction dataset preview:")
    print(transactions.head())

    print("\nMissing transaction values:")
    print(transactions.isnull().sum())

    print("\nDuplicate transaction IDs:")
    print(transactions["transaction_id"].duplicated().sum())
