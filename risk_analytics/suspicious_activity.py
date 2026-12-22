
import pandas as pd
from data_loader import load_data


def detect_suspicious_activity(transactions):

    # Work on a copy to preserve the original data
    df = transactions.copy()

    # Arrange transactions in chronological order
    df = df.sort_values(
        ["account_id", "transaction_datetime", "transaction_id"]
    ).reset_index(drop=True)

    amount = df["transaction_amount"]

    # R01: High-value transaction
    df["R01"] = (amount > 15000) & (amount <= 50000)

    # R02: Extreme-value transaction
    df["R02"] = amount > 50000

    # R04: Late-night transaction
    df["R04"] = df["transaction_datetime"].dt.hour < 5

    # R08: Restricted account activity
    df["R08"] = df["account_status"].isin(
        ["blocked", "inactive"]
    )

    # Initialize account-history-based rules
    for rule in ["R03", "R05", "R06", "R07"]:
        df[rule] = False

    # Analyze each bank account separately
    for account_id, group in df.groupby("account_id"):

        for position in range(len(group)):

            row = group.iloc[position]
            index = row.name
            current_time = row["transaction_datetime"]

            # Transactions preceding the current transaction
            history = group.iloc[:position]

            # R03: Three or more transactions in 10 minutes
            recent_transactions = history[
                history["transaction_datetime"] >=
                current_time - pd.Timedelta(minutes=10)
            ]

            df.at[index, "R03"] = len(recent_transactions) >= 2

            # R05: Three or more failed transactions in 24 hours
            recent_failures = history[
                (
                    history["transaction_datetime"] >=
                    current_time - pd.Timedelta(hours=24)
                )
                &
                (history["transaction_status"] == "failed")
            ]

            df.at[index, "R05"] = (
                row["transaction_status"] == "failed"
                and len(recent_failures) >= 2
            )

            # R06: Unusual spending based on historical debits
            previous_debits = history[
                (history["transaction_type"] == "debit")
                &
                (history["transaction_status"] == "success")
            ]

            if (
                row["transaction_type"] == "debit"
                and len(previous_debits) >= 3
            ):
                average_amount = previous_debits[
                    "transaction_amount"
                ].mean()

                df.at[index, "R06"] = (
                    row["transaction_amount"] > 3 * average_amount
                )

            # R07: Different cities within 30 minutes
            nearby_transactions = history[
                history["transaction_datetime"] >=
                current_time - pd.Timedelta(minutes=30)
            ]

            previous_locations = nearby_transactions[
                "transaction_location"
            ].str.strip().str.casefold()

            current_location = (
                row["transaction_location"].strip().casefold()
            )

            df.at[index, "R07"] = (
                previous_locations != current_location
            ).any()

    # Arrange all detection rules
    rule_columns = [
        "R01", "R02", "R03", "R04",
        "R05", "R06", "R07", "R08"
    ]

    # Count how many rules each transaction triggers
    df["rules_triggered"] = df[rule_columns].sum(axis=1)

    # Flag transactions that trigger at least one rule
    df["suspicious_flag"] = df[rule_columns].any(axis=1)

    return df


if __name__ == "__main__":

    transactions, accounts, customers, branches = load_data()

    results = detect_suspicious_activity(transactions)

    print("\n--- Suspicious Activity Detection Summary ---")

    for rule in [
        "R01", "R02", "R03", "R04",
        "R05", "R06", "R07", "R08"
    ]:
        print(f"{rule}: {results[rule].sum()} transactions")

    print("\nTotal transactions:", len(results))

    print(
        "Suspicious transactions:",
        results["suspicious_flag"].sum()
    )

    print(
        "Transactions with no indicators:",
        (~results["suspicious_flag"]).sum()
    )
