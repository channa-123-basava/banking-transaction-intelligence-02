
import unittest
import sys
from pathlib import Path

import pandas as pd


# Allow imports from the risk_analytics folder
sys.path.insert(
    0, str(Path(__file__).resolve().parents[1])
)

from suspicious_activity import detect_suspicious_activity
from risk_scoring import calculate_risk_score
from risk_classification import classify_risk


def make_transaction(
    transaction_id,
    time,
    amount=1000,
    account="ACC_TEST",
    transaction_type="debit",
    status="success",
    location="Bengaluru",
    account_status="active"
):

    return {
        "transaction_id": transaction_id,
        "account_id": account,
        "transaction_datetime": pd.Timestamp(time),
        "transaction_amount": amount,
        "transaction_type": transaction_type,
        "transaction_status": status,
        "transaction_location": location,
        "account_status": account_status
    }


class TestRiskAnalytics(unittest.TestCase):

    # Test 1: High and extreme transaction amount boundaries
    def test_amount_rules(self):

        df = pd.DataFrame([
            make_transaction("T1", "2026-10-01 10:00", 15000),
            make_transaction("T2", "2026-10-01 11:00", 15001),
            make_transaction("T3", "2026-10-01 12:00", 50000),
            make_transaction("T4", "2026-10-01 13:00", 50001)
        ])

        result = detect_suspicious_activity(df)

        self.assertEqual(result["R01"].sum(), 2)
        self.assertEqual(result["R02"].sum(), 1)

        # Ensure amount-related rules never overlap
        self.assertFalse(
            (result["R01"] & result["R02"]).any()
        )

    # Test 2: Rapid transaction detection
    def test_rapid_transactions(self):

        df = pd.DataFrame([
            make_transaction("T1", "2026-10-01 10:00"),
            make_transaction("T2", "2026-10-01 10:05"),
            make_transaction("T3", "2026-10-01 10:10"),
            make_transaction(
                "T4", "2026-10-01 10:08",
                account="OTHER_ACCOUNT"
            )
        ])

        result = detect_suspicious_activity(df)
        result = result.set_index("transaction_id")

        self.assertFalse(result.loc["T1", "R03"])
        self.assertFalse(result.loc["T2", "R03"])
        self.assertTrue(result.loc["T3", "R03"])
        self.assertFalse(result.loc["T4", "R03"])

    # Test 3: Late-night transaction boundaries
    def test_late_night(self):

        df = pd.DataFrame([
            make_transaction("T1", "2026-10-01 00:00"),
            make_transaction("T2", "2026-10-01 04:59"),
            make_transaction("T3", "2026-10-01 05:00")
        ])

        result = detect_suspicious_activity(df)
        result = result.set_index("transaction_id")

        self.assertTrue(result.loc["T1", "R04"])
        self.assertTrue(result.loc["T2", "R04"])
        self.assertFalse(result.loc["T3", "R04"])

    # Test 4: Repeated failed transactions
    def test_repeated_failures(self):

        df = pd.DataFrame([
            make_transaction(
                "T1", "2026-10-01 10:00", status="failed"
            ),
            make_transaction(
                "T2", "2026-10-01 12:00", status="failed"
            ),
            make_transaction(
                "T3", "2026-10-02 10:00", status="failed"
            ),
            make_transaction(
                "T4", "2026-10-02 10:05", status="success"
            )
        ])

        result = detect_suspicious_activity(df)
        result = result.set_index("transaction_id")

        self.assertFalse(result.loc["T2", "R05"])
        self.assertTrue(result.loc["T3", "R05"])
        self.assertFalse(result.loc["T4", "R05"])

    # Test 5: Unusual spending detection
    def test_unusual_spending(self):

        df = pd.DataFrame([
            make_transaction("T1", "2026-10-01 10:00", 100),
            make_transaction("T2", "2026-10-02 10:00", 100),
            make_transaction("T3", "2026-10-03 10:00", 100),

            make_transaction(
                "T4", "2026-10-04 10:00", 300,
                status="failed"
            ),

            make_transaction(
                "T5", "2026-10-05 10:00", 301
            )
        ])

        result = detect_suspicious_activity(df)
        result = result.set_index("transaction_id")

        self.assertFalse(result.loc["T3", "R06"])
        self.assertFalse(result.loc["T4", "R06"])
        self.assertTrue(result.loc["T5", "R06"])

    # Test 6: Geographic anomaly detection
    def test_geographic_anomaly(self):

        df = pd.DataFrame([
            make_transaction(
                "T1", "2026-10-01 10:00",
                location="Bengaluru"
            ),
            make_transaction(
                "T2", "2026-10-01 10:10",
                location=" bengaluru "
            ),
            make_transaction(
                "T3", "2026-10-01 10:30",
                location="Mumbai"
            ),
            make_transaction(
                "T4", "2026-10-01 11:01",
                location="Chennai"
            )
        ])

        result = detect_suspicious_activity(df)
        result = result.set_index("transaction_id")

        self.assertFalse(result.loc["T2", "R07"])
        self.assertTrue(result.loc["T3", "R07"])
        self.assertFalse(result.loc["T4", "R07"])

    # Test 7: Restricted account detection
    def test_restricted_accounts(self):

        df = pd.DataFrame([
            make_transaction(
                "T1", "2026-10-01 10:00",
                account="A1",
                account_status="blocked"
            ),
            make_transaction(
                "T2", "2026-10-01 11:00",
                account="A2",
                account_status="inactive"
            ),
            make_transaction(
                "T3", "2026-10-01 12:00",
                account="A3",
                account_status="active"
            )
        ])

        result = detect_suspicious_activity(df)
        result = result.set_index("transaction_id")

        self.assertTrue(result.loc["T1", "R08"])
        self.assertTrue(result.loc["T2", "R08"])
        self.assertFalse(result.loc["T3", "R08"])

    # Test 8: Risk scoring and maximum score limit
    def test_risk_scoring(self):

        df = pd.DataFrame([
            {
                "R01": True, "R02": False,
                "R03": False, "R04": True,
                "R05": False, "R06": False,
                "R07": False, "R08": False
            },
            {
                "R01": False, "R02": True,
                "R03": True, "R04": True,
                "R05": True, "R06": True,
                "R07": True, "R08": True
            }
        ])

        result = calculate_risk_score(df)

        self.assertEqual(result.loc[0, "risk_score"], 40)
        self.assertEqual(result.loc[1, "risk_score"], 100)

    # Test 9: Risk classification boundary values
    def test_risk_classification(self):

        expected = {
            0: "Low",
            29: "Low",
            30: "Medium",
            59: "Medium",
            60: "High",
            79: "High",
            80: "Critical",
            100: "Critical"
        }

        for score, level in expected.items():
            self.assertEqual(classify_risk(score), level)

    # Test 10: Original data must remain unchanged
    def test_preserve_original_data(self):

        df = pd.DataFrame([
            make_transaction("T1", "2026-10-01 10:00")
        ])

        original = df.copy(deep=True)

        detect_suspicious_activity(df)

        pd.testing.assert_frame_equal(df, original)


if __name__ == "__main__":
    unittest.main(verbosity=2)

