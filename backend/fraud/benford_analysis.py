"""
benford_analysis.py – Benford's Law digit frequency analysis.

Benford's Law states that in naturally occurring financial datasets,
the leading digit is NOT uniformly distributed. The digit 1 appears
~30% of the time, while 9 appears only ~4.6% of the time.

Significant deviation from this distribution is a strong indicator of
fabricated or manipulated financial figures.
"""
from __future__ import annotations

import logging
import math
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

try:
    from scipy.stats import chisquare
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False
    logger.warning("scipy not installed – using manual chi-square calculation")


# Benford's expected distribution (%)
BENFORD_EXPECTED_PCT = {
    1: 30.103, 2: 17.609, 3: 12.494, 4: 9.691,
    5: 7.918,  6: 6.695,  7: 5.799,  8: 5.115, 9: 4.576,
}


def get_leading_digit(number: float) -> Optional[int]:
    """Extract the leading (first) significant digit of a number."""
    if number is None or not math.isfinite(number) or number == 0:
        return None
    n = abs(number)
    # Shift to [1, 10) range
    while n >= 10:
        n /= 10
    while n < 1:
        n *= 10
    return int(n)


def compute_digit_frequencies(values: List[float]) -> Dict[int, float]:
    """
    Compute observed leading-digit frequencies (as percentages) from a list of values.
    Returns {digit: observed_pct} for digits 1-9.
    """
    digits = [get_leading_digit(v) for v in values]
    digits = [d for d in digits if d is not None]

    if not digits:
        return {}

    total = len(digits)
    freq: Dict[int, float] = {}
    for d in range(1, 10):
        count = digits.count(d)
        freq[d] = round(count / total * 100, 3)
    return freq


def manual_chi_square(observed: Dict[int, float],
                       expected: Dict[int, float],
                       n: int) -> Tuple[float, Optional[float]]:
    """Compute chi-square statistic manually without scipy."""
    chi2 = 0.0
    for digit in range(1, 10):
        obs_count = observed.get(digit, 0) / 100 * n
        exp_count = expected.get(digit, 0) / 100 * n
        if exp_count > 0:
            chi2 += (obs_count - exp_count) ** 2 / exp_count
    # p-value not computed without scipy
    return chi2, None


def benford_chi_square_test(
    observed_pct: Dict[int, float],
    n: int,
) -> Dict[str, Any]:
    """
    Perform chi-square goodness-of-fit test against Benford's distribution.

    Args:
        observed_pct: {digit: observed_percentage}
        n: total number of values tested

    Returns chi2 statistic and p-value (p-value < 0.05 = suspicious).
    """
    observed_counts = [observed_pct.get(d, 0) / 100 * n for d in range(1, 10)]
    expected_counts = [BENFORD_EXPECTED_PCT[d] / 100 * n for d in range(1, 10)]

    if SCIPY_AVAILABLE:
        try:
            chi2, p_value = chisquare(observed_counts, f_exp=expected_counts)
            return {"chi2": round(float(chi2), 3), "p_value": round(float(p_value), 4)}
        except Exception as exc:
            logger.warning("scipy chi-square failed: %s", exc)

    # Fallback: manual
    chi2 = sum(
        (o - e) ** 2 / e if e > 0 else 0
        for o, e in zip(observed_counts, expected_counts)
    )
    return {"chi2": round(chi2, 3), "p_value": None}


def compute_mad(observed_pct: Dict[int, float]) -> float:
    """
    Mean Absolute Deviation (MAD) from Benford's expected distribution.
    Nigrini's MAD interpretation:
      0.000 – 0.006  → Close conformance
      0.006 – 0.012  → Acceptable conformance
      0.012 – 0.015  → Marginal conformance
      > 0.015        → Nonconformance (suspicious)
    """
    deviations = []
    for digit, exp_pct in BENFORD_EXPECTED_PCT.items():
        obs_pct = observed_pct.get(digit, 0)
        deviations.append(abs(obs_pct / 100 - exp_pct / 100))
    return sum(deviations) / len(deviations)


def interpret_mad(mad: float) -> str:
    if mad <= 0.006:
        return "CLOSE_CONFORMANCE"
    elif mad <= 0.012:
        return "ACCEPTABLE_CONFORMANCE"
    elif mad <= 0.015:
        return "MARGINAL_CONFORMANCE"
    else:
        return "NONCONFORMANCE"


def compute_anomaly_per_digit(
    observed_pct: Dict[int, float]
) -> List[Dict]:
    """Return per-digit deviation from expected Benford distribution."""
    result = []
    for digit in range(1, 10):
        obs = observed_pct.get(digit, 0)
        exp = BENFORD_EXPECTED_PCT[digit]
        deviation = obs - exp
        result.append({
            "digit": digit,
            "observed_pct": round(obs, 2),
            "expected_pct": round(exp, 2),
            "deviation": round(deviation, 2),
            "anomalous": abs(deviation) > 5.0,  # > 5% deviation flagged
        })
    return result


def run_benford_analysis(
    financial_values: List[float],
    label: str = "Financial Dataset",
) -> Dict[str, Any]:
    """
    Full Benford's Law analysis on a list of financial figures.

    Args:
        financial_values: list of raw monetary values (all denominations)
        label: descriptive name for the dataset

    Returns:
        {
          label, n, observed_pct, expected_pct,
          chi2_test, mad, conformance,
          anomaly_score (0-100),
          per_digit_analysis,
          risk_level,
          findings
        }
    """
    # Filter valid positive numbers
    values = [v for v in financial_values if v and v > 0]
    n = len(values)

    if n < 30:
        return {
            "label": label,
            "n": n,
            "error": "Insufficient data (need at least 30 values for Benford analysis)",
            "anomaly_score": 50.0,
            "risk_level": "INDETERMINATE",
            "conformance": "INDETERMINATE",
        }

    observed_pct = compute_digit_frequencies(values)
    chi2_result = benford_chi_square_test(observed_pct, n)
    mad = compute_mad(observed_pct)
    conformance = interpret_mad(mad)
    per_digit = compute_anomaly_per_digit(observed_pct)

    # Anomaly score (0-100; higher = more suspicious)
    mad_score = min(mad / 0.02 * 100, 100)          # Scale MAD to 0-100
    chi2_score = (
        min(chi2_result["chi2"] / 30 * 100, 100) if chi2_result["chi2"] else 50.0
    )
    p_penalty = 0
    if chi2_result.get("p_value") is not None and chi2_result["p_value"] < 0.05:
        p_penalty = 20  # Statistically significant → add penalty
    anomaly_score = min((mad_score * 0.6 + chi2_score * 0.4) + p_penalty, 100)

    risk_level = (
        "CRITICAL" if anomaly_score >= 75
        else "HIGH" if anomaly_score >= 50
        else "MEDIUM" if anomaly_score >= 25
        else "LOW"
    )

    # Findings
    findings = []
    anomalous_digits = [p for p in per_digit if p["anomalous"]]
    if anomalous_digits:
        for ad in anomalous_digits:
            direction = "over-represented" if ad["deviation"] > 0 else "under-represented"
            findings.append(
                f"Digit {ad['digit']} is {direction} "
                f"({ad['observed_pct']:.1f}% vs expected {ad['expected_pct']:.1f}%)."
            )

    if conformance == "NONCONFORMANCE":
        findings.append("Dataset shows significant non-conformance with Benford's Law – manual review recommended.")

    if chi2_result.get("p_value") is not None and chi2_result["p_value"] < 0.05:
        findings.append(
            f"Chi-square test statistically significant (p={chi2_result['p_value']:.4f}) – "
            "distribution unlikely to be naturally occurring."
        )

    return {
        "label": label,
        "n": n,
        "observed_pct": observed_pct,
        "expected_pct": BENFORD_EXPECTED_PCT,
        "chi2_test": chi2_result,
        "mad": round(mad, 5),
        "conformance": conformance,
        "anomaly_score": round(anomaly_score, 1),
        "risk_level": risk_level,
        "per_digit_analysis": per_digit,
        "findings": findings,
    }


def extract_values_from_dataframe(
    df: pd.DataFrame,
    numeric_cols: Optional[List[str]] = None,
) -> List[float]:
    """Extract all numeric values from a DataFrame for Benford analysis."""
    if numeric_cols:
        cols = [c for c in numeric_cols if c in df.columns]
    else:
        cols = df.select_dtypes(include=[np.number]).columns.tolist()

    values = []
    for col in cols:
        values.extend(df[col].dropna().tolist())
    return [float(v) for v in values if v and v > 0]
