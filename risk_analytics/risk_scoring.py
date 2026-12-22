
from data_loader import load_data
from suspicious_activity import detect_suspicious_activity


# Risk points assigned to each detection rule
RISK_WEIGHTS = {
    "R01": 30,
    "R02": 50,
    "R03": 30,
    "R04": 10,
    "R05": 30,
    "R06": 25,
    "R07": 30,
    "R08": 40
}


def calculate_risk_score(transactions):

    # Preserve the original DataFrame
    df = transactions.copy()

    # Initialize risk score
    df["risk_score"] = 0

    # Add points for every triggered rule
    for rule, points in RISK_WEIGHTS.items():

        df["risk_score"] += (
            df[rule].astype(int) * points
        )

    # Restrict risk scores to a maximum of 100
    df["risk_score"] = df["risk_score"].clip(upper=100)

    return df


if __name__ == "__main__":

    transactions, accounts, customers, branches = load_data()

    detected = detect_suspicious_activity(transactions)

    scored = calculate_risk_score(detected)

    print("\n--- Risk Scoring Summary ---")

    print("Total transactions:", len(scored))

    print("Minimum risk score:", scored["risk_score"].min())

    print("Maximum risk score:", scored["risk_score"].max())

    print("Average risk score:", round(
        scored["risk_score"].mean(), 2
    ))

    print("\nRisk score distribution:")

    print(scored["risk_score"].value_counts().sort_index())

    print("\nTop 10 highest-risk transactions:")

    print(
        scored.nlargest(10, "risk_score")[
            [
                "transaction_id",
                "account_id",
                "transaction_amount",
                "rules_triggered",
                "risk_score"
            ]
        ].to_string(index=False)
    )
