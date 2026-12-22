
from pathlib import Path
import pandas as pd

from data_loader import load_data
from suspicious_activity import detect_suspicious_activity
from risk_scoring import calculate_risk_score, RISK_WEIGHTS
from risk_classification import apply_risk_classification


# Define the output directory
OUTPUT_DIR = Path(__file__).resolve().parent / "output"

RULE_NAMES = {
    "R01": "High Value Transaction",
    "R02": "Extreme Value Transaction",
    "R03": "Rapid Transactions",
    "R04": "Late Night Transaction",
    "R05": "Repeated Failed Transactions",
    "R06": "Unusual Spending",
    "R07": "Geographic Anomaly",
    "R08": "Restricted Account Activity"
}


def main():

    print("=" * 55)
    print("BANKING TRANSACTION INTELLIGENCE")
    print("MEMBER 4 - RISK ANALYTICS ENGINEER")
    print("=" * 55)

    # Create output directory if it does not exist
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Step 1: Load datasets
    transactions, accounts, customers, branches = load_data()

    # Step 2: Detect suspicious activity
    detected = detect_suspicious_activity(transactions)

    # Step 3: Calculate risk scores
    scored = calculate_risk_score(detected)

    # Step 4: Apply risk classification
    results = apply_risk_classification(scored)

    # Step 5: Add customer and branch information
    results = results.merge(
        accounts[["account_id", "customer_id", "branch_name"]],
        on="account_id",
        how="left",
        validate="many_to_one"
    )

    # Step 6: Generate readable risk reasons
    results["risk_reason"] = results.apply(
        lambda row: "; ".join(
            name for rule, name in RULE_NAMES.items()
            if row[rule]
        ) or "No Risk Indicators",
        axis=1
    )

    # Step 7: Identify flagged transactions
    suspicious = results[
        results["suspicious_flag"]
    ].copy()

    # Identify High and Critical risk transactions
    priority = results[
        results["risk_level"].isin(["High", "Critical"])
    ].copy()

    # Step 8: Generate account-level risk summary
    account_summary = results.groupby("account_id").agg(
        total_transactions=("transaction_id", "count"),
        total_transaction_amount=("transaction_amount", "sum"),
        suspicious_transactions=("suspicious_flag", "sum"),
        average_risk_score=("risk_score", "mean"),
        maximum_risk_score=("risk_score", "max")
    ).reset_index()

    account_summary["average_risk_score"] = (
        account_summary["average_risk_score"].round(2)
    )

    # Step 9: Generate customer-level risk summary
    customer_summary = results.groupby("customer_id").agg(
        total_transactions=("transaction_id", "count"),
        total_transaction_amount=("transaction_amount", "sum"),
        suspicious_transactions=("suspicious_flag", "sum"),
        average_risk_score=("risk_score", "mean"),
        maximum_risk_score=("risk_score", "max")
    ).reset_index()

    customer_summary["average_risk_score"] = (
        customer_summary["average_risk_score"].round(2)
    )

    # Step 10: Generate detection rule summary
    rule_summary = pd.DataFrame([
        {
            "rule_id": rule,
            "rule_name": name,
            "risk_points": RISK_WEIGHTS[rule],
            "detected_transactions": int(results[rule].sum())
        }
        for rule, name in RULE_NAMES.items()
    ])

    # Step 11: Generate risk level summary
    risk_summary = (
        results["risk_level"]
        .value_counts()
        .reindex(["Low", "Medium", "High", "Critical"], fill_value=0)
        .rename_axis("risk_level")
        .reset_index(name="transaction_count")
    )

    risk_summary["percentage"] = (
        risk_summary["transaction_count"] / len(results) * 100
    ).round(2)

    # Step 12: Export all results to CSV files
    results.to_csv(
        OUTPUT_DIR / "transaction_risk_scores.csv",
        index=False
    )

    suspicious.to_csv(
        OUTPUT_DIR / "suspicious_transactions.csv",
        index=False
    )

    priority.to_csv(
        OUTPUT_DIR / "high_priority_transactions.csv",
        index=False
    )

    account_summary.to_csv(
        OUTPUT_DIR / "account_risk_summary.csv",
        index=False
    )

    customer_summary.to_csv(
        OUTPUT_DIR / "customer_risk_summary.csv",
        index=False
    )

    rule_summary.to_csv(
        OUTPUT_DIR / "rule_detection_summary.csv",
        index=False
    )

    risk_summary.to_csv(
        OUTPUT_DIR / "risk_level_summary.csv",
        index=False
    )

    # Step 13: Display final execution summary
    print("\n" + "=" * 55)
    print("FINAL RISK ANALYTICS SUMMARY")
    print("=" * 55)

    print("Total transactions:", len(results))
    print("Suspicious transactions:", len(suspicious))
    print("High priority transactions:", len(priority))

    print("\nRisk Level Distribution:")
    print(risk_summary.to_string(index=False))

    print("\nDetection Rule Summary:")
    print(rule_summary.to_string(index=False))

    print("\nOutput directory:", OUTPUT_DIR)
    print("Seven CSV files generated successfully!")
    print("Risk analytics pipeline completed successfully!")


if __name__ == "__main__":
    main()
