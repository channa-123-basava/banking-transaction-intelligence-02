
from data_loader import load_data
from suspicious_activity import detect_suspicious_activity
from risk_scoring import calculate_risk_score


def classify_risk(score):
    """Classify a transaction based on its risk score."""

    if score >= 80:
        return "Critical"

    elif score >= 60:
        return "High"

    elif score >= 30:
        return "Medium"

    else:
        return "Low"


def apply_risk_classification(transactions):

    # Preserve the original DataFrame
    df = transactions.copy()

    # Apply risk classification to every transaction
    df["risk_level"] = df["risk_score"].apply(classify_risk)

    return df


if __name__ == "__main__":

    # Step 1: Load banking data
    transactions, accounts, customers, branches = load_data()

    # Step 2: Detect suspicious activity
    detected = detect_suspicious_activity(transactions)

    # Step 3: Calculate risk scores
    scored = calculate_risk_score(detected)

    # Step 4: Classify transaction risk
    classified = apply_risk_classification(scored)

    print("\n--- Risk Classification Summary ---")

    print("Total transactions:", len(classified))

    risk_order = ["Low", "Medium", "High", "Critical"]

    risk_counts = classified["risk_level"].value_counts().reindex(
        risk_order, fill_value=0
    )

    print("\nRisk level distribution:")

    print(risk_counts)

    print("\nRisk level percentages:")

    print((risk_counts / len(classified) * 100).round(2))

    print("\nHigh and Critical Risk Transactions:")

    high_risk = classified[
        classified["risk_level"].isin(["High", "Critical"])
    ]

    print(
        high_risk.sort_values(
            "risk_score", ascending=False
        )[
            [
                "transaction_id",
                "account_id",
                "transaction_amount",
                "rules_triggered",
                "risk_score",
                "risk_level"
            ]
        ].to_string(index=False)
    )
