"""Mission 04 – Seven-Rule Suspicious Transaction Detection & Risk Scoring Engine.

Implements configurable rules R01–R07 with explainable Low/Medium/High risk
scoring. Flagged outputs represent alerts requiring investigation, NOT proof
of fraud. Evaluates accepted transactions (`final_transactions.csv`) and, when
supplied, ETL-isolated inactive/blocked-account activity so R03/R06 patterns
seeded in raw data are also surfaced transparently with explicit `source_stream`.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from math import asin, cos, radians, sin, sqrt
from pathlib import Path
import sys
from typing import Any, Optional

import pandas as pd
import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


RULE_DESCRIPTIONS: dict[str, str] = {
    "R01": "High-Value Transaction exceeding configured threshold",
    "R02": "Rapid Consecutive Transactions within short minute interval",
    "R03": "High Daily Transaction Frequency (>10 transactions in one day)",
    "R04": "Geographical Anomaly across distant locations in short interval",
    "R05": "Repeated Failed Transactions Followed by Success",
    "R06": "Transaction Attempted on Inactive or Blocked Account",
    "R07": "Unusual Debit Spike compared to historical account debit mean",
}


@dataclass(frozen=True)
class DetectionConfig:
    """Thresholds, weights, and risk-category cutoffs loaded from YAML."""

    r01_high_value_amount: float
    r01_critical_amount: float
    r02_rapid_window_minutes: int
    r02_min_consecutive_count: int
    r03_max_daily_transactions: int
    r04_max_travel_km: float
    r04_short_window_minutes: int
    r04_impossible_speed_kmh: float
    r05_min_consecutive_failures: int
    r06_flagged_account_statuses: tuple[str, ...]
    r07_debit_spike_multiplier: float
    r07_min_historical_debits: int
    r07_min_spike_amount: float
    rule_weights: dict[str, int]
    low_max_score: int
    medium_max_score: int

    @classmethod
    def from_yaml(cls, path: Optional[Path] = None) -> "DetectionConfig":
        cfg_path = path or (PROJECT_ROOT / "config" / "detection_rules.yaml")
        data = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
        th = data["thresholds"]
        rc = data["risk_categories"]
        return cls(
            r01_high_value_amount=float(th["r01_high_value_amount"]),
            r01_critical_amount=float(th["r01_critical_amount"]),
            r02_rapid_window_minutes=int(th["r02_rapid_window_minutes"]),
            r02_min_consecutive_count=int(th["r02_min_consecutive_count"]),
            r03_max_daily_transactions=int(th["r03_max_daily_transactions"]),
            r04_max_travel_km=float(th["r04_max_travel_km"]),
            r04_short_window_minutes=int(th["r04_short_window_minutes"]),
            r04_impossible_speed_kmh=float(th["r04_impossible_speed_kmh"]),
            r05_min_consecutive_failures=int(th["r05_min_consecutive_failures"]),
            r06_flagged_account_statuses=tuple(
                s.lower() for s in th["r06_flagged_account_statuses"]
            ),
            r07_debit_spike_multiplier=float(th["r07_debit_spike_multiplier"]),
            r07_min_historical_debits=int(th["r07_min_historical_debits"]),
            r07_min_spike_amount=float(th["r07_min_spike_amount"]),
            rule_weights={k: int(v) for k, v in data["rule_weights"].items()},
            low_max_score=int(rc["low_max_score"]),
            medium_max_score=int(rc["medium_max_score"]),
        )


@dataclass
class Mission04Result:
    """Outputs and rule/risk breakdowns for Mission 04."""

    suspicious_transactions: pd.DataFrame
    risk_classification_report: pd.DataFrame
    account_risk_summary: pd.DataFrame
    detection_rule_summary: pd.DataFrame
    fraud_detection_summary: pd.DataFrame
    r04_not_evaluable_count: int
    output_paths: dict[str, Path]


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate great-circle distance in kilometers between two WGS84 coordinates."""
    r = 6371.0
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * r * asin(sqrt(a))


def load_location_coordinates(
    coords_path: Optional[Path] = None,
) -> dict[str, tuple[float, float]]:
    """Load verified city coordinates without inventing coordinates for unknown cities."""
    path = coords_path or (PROJECT_ROOT / "config" / "location_coordinates.csv")
    if not path.is_file():
        return {}
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    return {
        str(row["city"]).strip().lower(): (float(row["latitude"]), float(row["longitude"]))
        for _, row in df.iterrows()
    }


def classify_risk_score(score: int, cfg: DetectionConfig) -> str:
    if score <= cfg.low_max_score:
        return "Low Risk"
    if score <= cfg.medium_max_score:
        return "Medium Risk"
    return "High Risk"


def detect_suspicious_transactions(
    transactions_df: pd.DataFrame,
    accounts_df: pd.DataFrame,
    cfg: DetectionConfig,
    location_coords: dict[str, tuple[float, float]],
    source_stream: str = "FINAL_ACCEPTED",
    detection_timestamp: Optional[str] = None,
) -> tuple[pd.DataFrame, int]:
    """Evaluate all seven rules R01-R07 independently on a transaction DataFrame."""
    if transactions_df.empty:
        cols = [
            "transaction_id",
            "account_id",
            "customer_id",
            "transaction_amount",
            "transaction_datetime",
            "detection_rule_id",
            "risk_category",
            "risk_score",
            "reason_for_flagging",
            "detection_timestamp",
            "investigation_status",
            "source_stream",
        ]
        return pd.DataFrame(columns=cols), 0

    df = transactions_df.copy()
    df["amt"] = pd.to_numeric(df["transaction_amount"], errors="coerce").fillna(0.0)
    df["dt"] = pd.to_datetime(
        df["transaction_date"].astype(str) + " " + df["transaction_time"].astype(str),
        errors="coerce",
    )
    df["tx_type"] = df["transaction_type"].astype(str).str.strip().str.lower()
    df["tx_status"] = df["transaction_status"].astype(str).str.strip().str.lower()
    df["loc_clean"] = df["transaction_location"].astype(str).str.strip()
    if "account_status" in df.columns:
        df["acct_status"] = df["account_status"].astype(str).str.strip().str.lower()
    elif "account_status" in accounts_df.columns:
        acct_status_map = dict(
            zip(
                accounts_df["account_id"].astype(str).str.strip(),
                accounts_df["account_status"].astype(str).str.strip().str.lower(),
            )
        )
        df["acct_status"] = df["account_id"].astype(str).str.strip().map(acct_status_map).fillna("")
    else:
        df["acct_status"] = ""

    acct_to_cust = dict(
        zip(
            accounts_df["account_id"].astype(str).str.strip(),
            accounts_df["customer_id"].astype(str).str.strip(),
        )
    )
    df["customer_id"] = df["account_id"].astype(str).str.strip().map(acct_to_cust).fillna("UNKNOWN")

    # Map tx_id -> list of (rule_id, reason)
    alerts_by_idx: dict[int, list[tuple[str, str]]] = defaultdict(list)

    # R01: High-Value Transaction
    for idx, row in df[df["amt"] >= cfg.r01_high_value_amount].iterrows():
        alerts_by_idx[idx].append(
            (
                "R01",
                f"High-value transaction INR {row['amt']:,.2f} >= threshold INR {cfg.r01_high_value_amount:,.2f}",
            )
        )

    # Sort per account chronologically for temporal rules (R02, R04, R05)
    df_sorted = df.dropna(subset=["dt"]).sort_values(["account_id", "dt", "transaction_id"])

    # R02: Rapid consecutive transactions within <= r02_rapid_window_minutes
    for aid, grp in df_sorted.groupby("account_id"):
        if len(grp) < cfg.r02_min_consecutive_count:
            continue
        indices = grp.index.tolist()
        dts = grp["dt"].tolist()
        flagged_rapid: set[int] = set()
        for i in range(1, len(indices)):
            gap_min = (dts[i] - dts[i - 1]).total_seconds() / 60.0
            if gap_min <= cfg.r02_rapid_window_minutes:
                flagged_rapid.add(indices[i - 1])
                flagged_rapid.add(indices[i])
        for r_idx in sorted(flagged_rapid):
            alerts_by_idx[r_idx].append(
                (
                    "R02",
                    f"Rapid transaction sequence on account {aid} within <= {cfg.r02_rapid_window_minutes} minutes",
                )
            )

    # R03: High daily transaction frequency (> 10 tx in one calendar day)
    daily_counts = df.groupby(["account_id", "transaction_date"]).size()
    high_freq_keys = set(daily_counts[daily_counts > cfg.r03_max_daily_transactions].index)
    if high_freq_keys:
        for idx, row in df.iterrows():
            key = (row["account_id"], row["transaction_date"])
            if key in high_freq_keys:
                cnt = int(daily_counts[key])
                alerts_by_idx[idx].append(
                    (
                        "R03",
                        f"High daily frequency: {cnt} transactions on {row['transaction_date']} (>{cfg.r03_max_daily_transactions})",
                    )
                )

    # R04: Geographical Anomaly using verified coordinates only
    r04_not_evaluable_count = 0
    for aid, grp in df_sorted.groupby("account_id"):
        indices = grp.index.tolist()
        dts = grp["dt"].tolist()
        locs = grp["loc_clean"].tolist()
        for i in range(1, len(indices)):
            prev_loc = locs[i - 1]
            curr_loc = locs[i]
            if not prev_loc or not curr_loc or prev_loc.lower() == curr_loc.lower():
                continue
            gap_min = (dts[i] - dts[i - 1]).total_seconds() / 60.0
            if gap_min > cfg.r04_short_window_minutes:
                continue
            c1 = location_coords.get(prev_loc.lower())
            c2 = location_coords.get(curr_loc.lower())
            if c1 is None or c2 is None:
                r04_not_evaluable_count += 1
                continue
            dist_km = haversine_km(c1[0], c1[1], c2[0], c2[1])
            speed_kmh = dist_km / max(gap_min / 60.0, 1e-4)
            if dist_km >= cfg.r04_max_travel_km and speed_kmh >= cfg.r04_impossible_speed_kmh:
                alerts_by_idx[indices[i]].append(
                    (
                        "R04",
                        f"Geographical anomaly: {prev_loc} -> {curr_loc} ({dist_km:.0f} km in {gap_min:.1f} min, ~{speed_kmh:.0f} km/h)",
                    )
                )

    # R05: Repeated failed transactions followed by success
    for aid, grp in df_sorted.groupby("account_id"):
        indices = grp.index.tolist()
        statuses = grp["tx_status"].tolist()
        fail_streak: list[int] = []
        for pos, st in enumerate(statuses):
            if st == "failed":
                fail_streak.append(indices[pos])
            elif st == "success":
                if len(fail_streak) >= cfg.r05_min_consecutive_failures:
                    alerts_by_idx[indices[pos]].append(
                        (
                            "R05",
                            f"Success following {len(fail_streak)} consecutive failed transactions on account {aid}",
                        )
                    )
                fail_streak = []
            else:
                fail_streak = []

    # R06: Inactive or Blocked Accounts
    for idx, row in df[df["acct_status"].isin(cfg.r06_flagged_account_statuses)].iterrows():
        alerts_by_idx[idx].append(
            (
                "R06",
                f"Transaction attempted on {row['acct_status']} account {row['account_id']}",
            )
        )

    # R07: Unusual Debit Behaviour (leave-one-out historical mean comparison)
    debits = df[df["tx_type"] == "debit"]
    for aid, grp in debits.groupby("account_id"):
        if len(grp) < cfg.r07_min_historical_debits:
            continue
        total_debit = float(grp["amt"].sum())
        cnt = len(grp)
        for idx, row in grp.iterrows():
            amt = float(row["amt"])
            if amt < cfg.r07_min_spike_amount:
                continue
            other_mean = (total_debit - amt) / (cnt - 1)
            if other_mean > 0 and amt >= cfg.r07_debit_spike_multiplier * other_mean:
                ratio = amt / other_mean
                alerts_by_idx[idx].append(
                    (
                        "R07",
                        f"Unusual debit INR {amt:,.2f} is {ratio:.1f}x peer debit mean (INR {other_mean:,.2f})",
                    )
                )

    ts_now = detection_timestamp or datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    records: list[dict[str, Any]] = []
    for idx, rule_hits in sorted(alerts_by_idx.items()):
        row = df.loc[idx]
        unique_rules = sorted({r_id for r_id, _ in rule_hits})
        score = sum(cfg.rule_weights.get(r_id, 20) for r_id in unique_rules)
        if "R01" in unique_rules and float(row["amt"]) >= cfg.r01_critical_amount:
            score += 15
        if len(unique_rules) >= 2:
            score += 10
        score = min(score, 100)
        risk_cat = classify_risk_score(score, cfg)
        reasons_joined = " | ".join(msg for _, msg in rule_hits)
        records.append(
            {
                "transaction_id": row["transaction_id"],
                "account_id": row["account_id"],
                "customer_id": row["customer_id"],
                "transaction_amount": f"{float(row['amt']):.2f}",
                "transaction_datetime": f"{row['transaction_date']} {row['transaction_time']}",
                "detection_rule_id": "; ".join(unique_rules),
                "risk_category": risk_cat,
                "risk_score": score,
                "reason_for_flagging": reasons_joined,
                "detection_timestamp": ts_now,
                "investigation_status": "Pending Investigation",
                "source_stream": source_stream,
            }
        )

    out_df = pd.DataFrame(records)
    if not out_df.empty:
        out_df = out_df.sort_values(["risk_score", "transaction_id"], ascending=[False, True]).reset_index(drop=True)
    return out_df, r04_not_evaluable_count


def _pick_existing(primary: Path, *fallbacks: Path) -> Path:
    for candidate in (primary, *fallbacks):
        if candidate.is_file():
            return candidate
    return primary


def run_mission_04(
    final_transactions_path: Path = PROJECT_ROOT / "final_handover" / "final_transactions.csv",
    accounts_path: Path = PROJECT_ROOT / "final_handover" / "clean_accounts.csv",
    inactive_blocked_path: Optional[Path] = PROJECT_ROOT / "reports" / "mission_02" / "inactive_blocked_transactions.csv",
    rules_config_path: Optional[Path] = None,
    coords_path: Optional[Path] = None,
    output_dir: Path = PROJECT_ROOT / "reports" / "mission_04",
) -> Mission04Result:
    """Execute 7-rule detection and generate all 5 Mission 04 investigation reports."""
    output_dir.mkdir(parents=True, exist_ok=True)
    final_transactions_path = _pick_existing(
        final_transactions_path,
        PROJECT_ROOT / "reports" / "mission_02" / "cleaned_transactions.csv",
        PROJECT_ROOT / "output" / "final_handover" / "final_transactions.csv",
    )
    accounts_path = _pick_existing(
        accounts_path,
        PROJECT_ROOT / "reports" / "mission_01" / "clean_accounts.csv",
        PROJECT_ROOT / "output" / "final_handover" / "clean_accounts.csv",
    )
    cfg = DetectionConfig.from_yaml(rules_config_path)
    coords = load_location_coordinates(coords_path)

    fin_tx = pd.read_csv(final_transactions_path, dtype=str, keep_default_na=False)
    accounts_df = pd.read_csv(accounts_path, dtype=str, keep_default_na=False)
    # Enrich accounts with raw account metadata when evaluating inactive/blocked stream
    raw_accounts_path = PROJECT_ROOT / "Data" / "Raw" / "accounts.csv"
    if raw_accounts_path.is_file():
        raw_acc = pd.read_csv(raw_accounts_path, dtype=str, keep_default_na=False)
        all_accounts = pd.concat([accounts_df, raw_acc], ignore_index=True).drop_duplicates("account_id")
    else:
        all_accounts = accounts_df

    ts_now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    fin_alerts, r04_na_fin = detect_suspicious_transactions(
        fin_tx, accounts_df, cfg, coords, source_stream="FINAL_ACCEPTED", detection_timestamp=ts_now
    )

    frames = [fin_alerts]
    r04_na_total = r04_na_fin
    total_evaluated = len(fin_tx)

    if inactive_blocked_path is not None and inactive_blocked_path.is_file():
        inact_df = pd.read_csv(inactive_blocked_path, dtype=str, keep_default_na=False)
        if not inact_df.empty:
            inact_alerts, r04_na_inact = detect_suspicious_transactions(
                inact_df,
                all_accounts,
                cfg,
                coords,
                source_stream="ETL_INACTIVE_BLOCKED_REVIEW",
                detection_timestamp=ts_now,
            )
            frames.append(inact_alerts)
            r04_na_total += r04_na_inact
            total_evaluated += len(inact_df)

    non_empty = [f for f in frames if not f.empty]
    suspicious_df = (
        pd.concat(non_empty, ignore_index=True)
        .sort_values(["risk_score", "transaction_id"], ascending=[False, True])
        .reset_index(drop=True)
        if non_empty
        else fin_alerts
    )

    # Report 2: risk_classification_report.csv
    risk_rows = []
    for cat in ("High Risk", "Medium Risk", "Low Risk"):
        sub = suspicious_df[suspicious_df["risk_category"] == cat] if not suspicious_df.empty else suspicious_df
        risk_rows.append(
            {
                "risk_category": cat,
                "flagged_transaction_count": len(sub),
                "unique_accounts_affected": int(sub["account_id"].nunique()) if not sub.empty else 0,
                "total_flagged_amount": round(float(sub["transaction_amount"].astype(float).sum()), 2) if not sub.empty else 0.0,
                "pct_of_alerts": round((len(sub) / len(suspicious_df)) * 100, 2) if not suspicious_df.empty else 0.0,
                "action_note": "Alert indicates investigation priority, NOT proof of fraud.",
            }
        )
    risk_df = pd.DataFrame(risk_rows)

    # Report 3: account_risk_summary.csv
    if not suspicious_df.empty:
        acct_rows = []
        for aid, grp in suspicious_df.groupby("account_id"):
            max_score = int(grp["risk_score"].max())
            rules_triggered = sorted(
                {r.strip() for val in grp["detection_rule_id"] for r in str(val).split(";") if r.strip()}
            )
            acct_rows.append(
                {
                    "account_id": aid,
                    "customer_id": grp["customer_id"].iloc[0],
                    "flagged_tx_count": len(grp),
                    "max_risk_score": max_score,
                    "highest_risk_category": classify_risk_score(max_score, cfg),
                    "rules_triggered": "; ".join(rules_triggered),
                    "total_flagged_amount": round(float(grp["transaction_amount"].astype(float).sum()), 2),
                    "source_streams": "; ".join(sorted(set(grp["source_stream"]))),
                }
            )
        acct_risk_df = pd.DataFrame(acct_rows).sort_values(
            ["max_risk_score", "flagged_tx_count", "account_id"], ascending=[False, False, True]
        ).reset_index(drop=True)
    else:
        acct_risk_df = pd.DataFrame(
            columns=["account_id", "customer_id", "flagged_tx_count", "max_risk_score", "highest_risk_category", "rules_triggered", "total_flagged_amount", "source_streams"]
        )

    # Report 4: detection_rule_summary.csv
    rule_summary_rows = []
    for r_id in ("R01", "R02", "R03", "R04", "R05", "R06", "R07"):
        hits_all = (
            suspicious_df[suspicious_df["detection_rule_id"].str.contains(r_id, na=False)]
            if not suspicious_df.empty
            else suspicious_df
        )
        hits_fin = (
            hits_all[hits_all["source_stream"] == "FINAL_ACCEPTED"]
            if not hits_all.empty
            else hits_all
        )
        hits_inact = (
            hits_all[hits_all["source_stream"] == "ETL_INACTIVE_BLOCKED_REVIEW"]
            if not hits_all.empty
            else hits_all
        )
        rule_summary_rows.append(
            {
                "rule_id": r_id,
                "description": RULE_DESCRIPTIONS[r_id],
                "rule_weight": cfg.rule_weights.get(r_id, 0),
                "final_accepted_alerts": len(hits_fin),
                "inactive_blocked_stream_alerts": len(hits_inact),
                "total_alerts": len(hits_all),
                "unique_accounts_flagged": int(hits_all["account_id"].nunique()) if not hits_all.empty else 0,
                "evaluable_status": (
                    f"Evaluated ({r04_na_total} skipped missing coordinates)"
                    if r_id == "R04" and r04_na_total > 0
                    else "Evaluated"
                ),
            }
        )
    rule_summary_df = pd.DataFrame(rule_summary_rows)

    # Report 5: fraud_detection_summary.csv
    high_risk_accounts = int((acct_risk_df["highest_risk_category"] == "High Risk").sum()) if not acct_risk_df.empty else 0
    summary_df = pd.DataFrame(
        [
            {"metric": "Total transactions evaluated (accepted + inactive/blocked stream)", "value": total_evaluated},
            {"metric": "Final accepted transactions evaluated", "value": len(fin_tx)},
            {"metric": "Total suspicious alerts requiring investigation", "value": len(suspicious_df)},
            {"metric": "Alerts in FINAL_ACCEPTED stream", "value": len(fin_alerts)},
            {"metric": "Alerts in ETL_INACTIVE_BLOCKED_REVIEW stream", "value": len(suspicious_df) - len(fin_alerts)},
            {"metric": "Unique accounts flagged for investigation", "value": len(acct_risk_df)},
            {"metric": "High-risk accounts", "value": high_risk_accounts},
            {"metric": "High-risk transaction alerts", "value": int((suspicious_df["risk_category"] == "High Risk").sum()) if not suspicious_df.empty else 0},
            {"metric": "Medium-risk transaction alerts", "value": int((suspicious_df["risk_category"] == "Medium Risk").sum()) if not suspicious_df.empty else 0},
            {"metric": "Low-risk transaction alerts", "value": int((suspicious_df["risk_category"] == "Low Risk").sum()) if not suspicious_df.empty else 0},
            {"metric": "R04 pairs marked not evaluable (missing coords)", "value": r04_na_total},
        ]
    )

    out_paths = {
        "suspicious_transactions": output_dir / "suspicious_transactions.csv",
        "risk_classification_report": output_dir / "risk_classification_report.csv",
        "account_risk_summary": output_dir / "account_risk_summary.csv",
        "detection_rule_summary": output_dir / "detection_rule_summary.csv",
        "fraud_detection_summary": output_dir / "fraud_detection_summary.csv",
    }

    suspicious_df.to_csv(out_paths["suspicious_transactions"], index=False, encoding="utf-8")
    risk_df.to_csv(out_paths["risk_classification_report"], index=False, encoding="utf-8")
    acct_risk_df.to_csv(out_paths["account_risk_summary"], index=False, encoding="utf-8")
    rule_summary_df.to_csv(out_paths["detection_rule_summary"], index=False, encoding="utf-8")
    summary_df.to_csv(out_paths["fraud_detection_summary"], index=False, encoding="utf-8")

    return Mission04Result(
        suspicious_transactions=suspicious_df,
        risk_classification_report=risk_df,
        account_risk_summary=acct_risk_df,
        detection_rule_summary=rule_summary_df,
        fraud_detection_summary=summary_df,
        r04_not_evaluable_count=r04_na_total,
        output_paths=out_paths,
    )


if __name__ == "__main__":
    result = run_mission_04()
    print("Detection Rule Summary:\n", result.detection_rule_summary.to_string(index=False))
    print("\nRisk Classification:\n", result.risk_classification_report.to_string(index=False))
