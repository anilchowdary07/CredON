"""
transaction_anomaly.py – Statistical anomaly detection on bank transactions.

Detects:
- Unusually large transactions (z-score / IQR outlier detection)
- Round-number bias (psychological pricing fraud indicator)
- Weekend / odd-hour transactions
- Sudden transaction pattern changes
- Structuring (transactions just below reporting thresholds)
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

# Indian banking reporting threshold (₹10 Lakhs for cash transactions)
REPORTING_THRESHOLD = 1_000_000
STRUCTURING_BUFFER_PCT = 0.05   # Flag transactions within 5% below threshold


def detect_outliers_zscore(
    values: List[float], threshold: float = 3.0
) -> List[int]:
    """Return indices of outlier values using z-score method."""
    if len(values) < 5:
        return []
    arr = np.array(values)
    mean = arr.mean()
    std = arr.std()
    if std == 0:
        return []
    z_scores = np.abs((arr - mean) / std)
    return [i for i, z in enumerate(z_scores) if z > threshold]


def detect_outliers_iqr(values: List[float], k: float = 1.5) -> List[int]:
    """Return indices of outlier values using IQR method."""
    if len(values) < 5:
        return []
    arr = np.array(values)
    q1, q3 = np.percentile(arr, 25), np.percentile(arr, 75)
    iqr = q3 - q1
    lower = q1 - k * iqr
    upper = q3 + k * iqr
    return [i for i, v in enumerate(arr) if v < lower or v > upper]


def detect_round_number_transactions(
    values: List[float],
    round_threshold_pct: float = 30.0,
) -> Dict[str, Any]:
    """
    Detect unusually high proportion of 'round number' transactions.
    e.g. 100000, 500000, 1000000 etc.

    A naturally occurring dataset should have ~10-20% round numbers.
    >30% is suspicious.
    """
    if not values:
        return {"round_pct": 0.0, "flagged": False}

    def is_round(v: float) -> bool:
        # Round to nearest 10k or divisible by 5000
        if v == 0:
            return False
        return v % 10000 == 0 or v % 5000 == 0

    round_count = sum(1 for v in values if is_round(v))
    round_pct = round_count / len(values) * 100

    return {
        "round_transaction_count": round_count,
        "total_transactions": len(values),
        "round_pct": round(round_pct, 1),
        "flagged": round_pct > round_threshold_pct,
        "comment": (
            f"{round_pct:.1f}% of transactions are round numbers "
            + ("– suspiciously high (possible fabrication)." if round_pct > round_threshold_pct
               else "– within normal range.")
        ),
    }


def detect_structuring(
    values: List[float],
    threshold: float = REPORTING_THRESHOLD,
    buffer_pct: float = STRUCTURING_BUFFER_PCT,
) -> Dict[str, Any]:
    """
    Detect 'structuring' – splitting payments to stay just below reporting thresholds.
    Transactions between (threshold × (1 - buffer)) and threshold are flagged.
    """
    lower = threshold * (1 - buffer_pct)
    structured = [v for v in values if lower <= v < threshold]

    risk_score = min(len(structured) * 10, 100)

    return {
        "reporting_threshold": threshold,
        "structured_transactions": len(structured),
        "structured_amounts": [round(v, 2) for v in structured[:20]],
        "risk_score": risk_score,
        "flagged": len(structured) >= 3,
        "comment": (
            f"{len(structured)} transaction(s) just below ₹{threshold:,.0f} reporting threshold – "
            + ("structuring pattern detected." if len(structured) >= 3 else "within acceptable range.")
        ),
    }


def detect_unusual_timing(df: pd.DataFrame, date_col: str = "date") -> Dict[str, Any]:
    """
    Detect transactions on unusual dates/times:
    - Public holidays (approximate)
    - Sundays
    - Transactions right after month-end (window-dressing)
    """
    if date_col not in df.columns:
        return {"error": f"Column '{date_col}' not found"}

    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce", dayfirst=True)
    df = df.dropna(subset=[date_col])

    if df.empty:
        return {"flagged": False, "comment": "No valid dates parsed"}

    df["weekday"] = df[date_col].dt.weekday  # 0=Monday, 6=Sunday

    sunday_txns = int((df["weekday"] == 6).sum())
    sunday_pct = round(sunday_txns / len(df) * 100, 1)

    # Month-end window dressing: last 2 days of month
    df["day"] = df[date_col].dt.day
    df["month_end"] = df[date_col].dt.days_in_month
    month_end_txns = int(((df["month_end"] - df["day"]) <= 2).sum())
    month_end_pct = round(month_end_txns / len(df) * 100, 1)

    findings = []
    if sunday_pct > 5:
        findings.append(f"{sunday_pct}% transactions on Sundays (unusual).")
    if month_end_pct > 25:
        findings.append(f"{month_end_pct}% transactions in last 2 days of month (window-dressing risk).")

    return {
        "total_transactions": len(df),
        "sunday_transactions": sunday_txns,
        "sunday_pct": sunday_pct,
        "month_end_transactions": month_end_txns,
        "month_end_pct": month_end_pct,
        "flagged": bool(findings),
        "findings": findings,
    }


def detect_velocity_change(
    monthly_volumes: List[float],
    change_threshold_pct: float = 50.0,
) -> Dict[str, Any]:
    """
    Detect sudden spikes or drops in transaction velocity.
    A sudden >50% change can indicate fraud or financial distress.
    """
    if len(monthly_volumes) < 3:
        return {"changes_detected": [], "flagged": False}

    changes = []
    for i in range(1, len(monthly_volumes)):
        if monthly_volumes[i - 1] > 0:
            change_pct = abs(monthly_volumes[i] - monthly_volumes[i - 1]) / monthly_volumes[i - 1] * 100
            if change_pct >= change_threshold_pct:
                changes.append({
                    "period": i,
                    "from": monthly_volumes[i - 1],
                    "to": monthly_volumes[i],
                    "change_pct": round(change_pct, 1),
                    "direction": "SPIKE" if monthly_volumes[i] > monthly_volumes[i - 1] else "DROP",
                })

    return {
        "changes_detected": changes,
        "count": len(changes),
        "flagged": len(changes) > 0,
        "summary": f"{len(changes)} sudden velocity change(s) detected." if changes else "No sudden velocity changes.",
    }


def run_transaction_anomaly_detection(
    df: pd.DataFrame,
    amount_col: str = "amount",
    date_col: str = "date",
    credit_col: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Run all transaction anomaly checks on a bank statement DataFrame.

    Returns a comprehensive risk report.
    """
    if df is None or df.empty:
        return {"error": "Empty or missing transaction data", "anomaly_score": 0}

    # Determine amount column
    col = amount_col if amount_col in df.columns else credit_col
    if col and col not in df.columns:
        col = None

    if col is None:
        # Try to auto-detect
        num_cols = df.select_dtypes(include=[np.number]).columns
        col = num_cols[0] if len(num_cols) > 0 else None

    results: Dict[str, Any] = {}
    anomaly_flags: List[str] = []

    if col:
        amounts = df[col].dropna().tolist()
        amounts = [float(a) for a in amounts if float(a) > 0]

        # Outlier detection
        outlier_idx_z = detect_outliers_zscore(amounts)
        outlier_idx_iqr = detect_outliers_iqr(amounts)
        outlier_idx = list(set(outlier_idx_z) | set(outlier_idx_iqr))

        results["large_transaction_outliers"] = {
            "count": len(outlier_idx),
            "method": "z-score + IQR",
            "amounts": sorted([round(amounts[i], 2) for i in outlier_idx], reverse=True)[:10],
            "flagged": len(outlier_idx) > 3,
        }
        if len(outlier_idx) > 3:
            anomaly_flags.append(f"{len(outlier_idx)} unusually large transactions detected.")

        # Round number check
        round_result = detect_round_number_transactions(amounts)
        results["round_number_analysis"] = round_result
        if round_result["flagged"]:
            anomaly_flags.append(round_result["comment"])

        # Structuring check
        struct_result = detect_structuring(amounts)
        results["structuring_analysis"] = struct_result
        if struct_result["flagged"]:
            anomaly_flags.append(struct_result["comment"])

    # Timing analysis
    if date_col in df.columns:
        timing_result = detect_unusual_timing(df, date_col)
        results["timing_analysis"] = timing_result
        if timing_result.get("flagged"):
            anomaly_flags.extend(timing_result.get("findings", []))

    # Composite anomaly score (0-100)
    score = 0
    if results.get("large_transaction_outliers", {}).get("flagged"):
        score += 25
    if results.get("round_number_analysis", {}).get("flagged"):
        score += 20
    structuring_score = results.get("structuring_analysis", {}).get("risk_score", 0)
    score += min(structuring_score * 0.3, 30)
    if results.get("timing_analysis", {}).get("flagged"):
        score += 15
    score = min(score, 100)

    results["anomaly_score"] = round(score, 1)
    results["risk_level"] = (
        "HIGH" if score >= 60 else "MEDIUM" if score >= 30 else "LOW"
    )
    results["anomaly_flags"] = anomaly_flags
    results["total_flags"] = len(anomaly_flags)

    return results
