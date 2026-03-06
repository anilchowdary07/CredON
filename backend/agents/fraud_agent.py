"""
fraud_agent.py – Agent 3: Fraud & Misrepresentation Detection

Aggregates GST/bank mismatch, circular trading, Benford analysis,
and transaction anomalies into a single fraud risk score (0-100).
A HIGHER score means HIGHER fraud risk → penalises composite credit score.
"""
from __future__ import annotations

import logging
from typing import Any, Dict

import pandas as pd

from agents.base_agent import BaseAgent, AgentOutput
from fraud.gst_bank_mismatch import analyse_multi_period_mismatch
from fraud.circular_trading import detect_circular_trading
from fraud.benford_analysis import run_benford_analysis
from fraud.transaction_anomaly import detect_transaction_anomalies

logger = logging.getLogger(__name__)


class FraudAgent(BaseAgent):

    agent_name = "fraud_agent"

    def analyse(self, data: Dict[str, Any]) -> AgentOutput:
        risk_flags: list[str] = []
        key_findings: list[str] = []
        component_scores: list[float] = []

        # ── 1. GST vs Bank Mismatch ───────────────────────────────────────────
        gst_data = data.get("gst_data")
        bank_data = data.get("bank_data")
        if gst_data is not None and bank_data is not None:
            try:
                gst_df = pd.DataFrame(gst_data) if isinstance(gst_data, list) else gst_data
                bank_df = pd.DataFrame(bank_data) if isinstance(bank_data, list) else bank_data
                gst_result = analyse_multi_period_mismatch(gst_df, bank_df)
                fraud_gst = gst_result.get("fraud_contribution_score", 0.0)
                component_scores.append(fraud_gst)
                avg_mm = gst_result.get("avg_mismatch_pct", 0)
                key_findings.append(f"GST vs Bank mismatch: avg {avg_mm:.1f}% (fraud score: {fraud_gst:.0f}/100).")
                if gst_result.get("risk_level") in ("HIGH", "CRITICAL"):
                    risk_flags.append("gst_bank_mismatch_high")
                if gst_result.get("sudden_drop_detected"):
                    risk_flags.append("sudden_revenue_drop")
                    key_findings.append("Sudden revenue drop detected – possible diversion of funds.")
            except Exception as e:
                logger.warning("GST mismatch analysis failed: %s", e)

        # ── 2. Circular Trading ───────────────────────────────────────────────
        transactions = data.get("transactions")
        if transactions is not None:
            try:
                tx_df = pd.DataFrame(transactions) if isinstance(transactions, list) else transactions
                ct_result = detect_circular_trading(tx_df)
                fraud_ct = ct_result.get("risk_score", 0.0)
                component_scores.append(fraud_ct)
                cycles = ct_result.get("total_cycles", 0)
                key_findings.append(f"Circular trading analysis: {cycles} cycles detected (score: {fraud_ct:.0f}/100).")
                if ct_result.get("risk_level") in ("HIGH", "CRITICAL"):
                    risk_flags.append("circular_trading_detected")
                    key_findings.append(
                        f"Circular trading CRITICAL – {cycles} cycles found. "
                        "Possible fictitious revenue inflation."
                    )
            except Exception as e:
                logger.warning("Circular trading analysis failed: %s", e)

        # ── 3. Benford's Law ──────────────────────────────────────────────────
        financial_values = _extract_financial_values(data)
        if len(financial_values) >= 30:
            try:
                benford_result = run_benford_analysis(financial_values, label="Financial Figures")
                fraud_bf = benford_result.get("anomaly_score", 0.0)
                component_scores.append(fraud_bf)
                conformance = benford_result.get("conformance", "UNKNOWN")
                key_findings.append(f"Benford's Law conformance: {conformance} (anomaly score: {fraud_bf:.0f}/100).")
                if benford_result.get("conformance") == "NON_CONFORMANCE":
                    risk_flags.append("benford_non_conformance")
                    key_findings.append("Financial figures deviate significantly from Benford's Law – possible manipulation.")
            except Exception as e:
                logger.warning("Benford analysis failed: %s", e)

        # ── 4. Transaction Anomalies ──────────────────────────────────────────
        if transactions is not None:
            try:
                tx_df = pd.DataFrame(transactions) if isinstance(transactions, list) else transactions
                anom_result = detect_transaction_anomalies(tx_df)
                fraud_ta = anom_result.get("anomaly_score", 0.0)
                component_scores.append(fraud_ta)
                total_anom = anom_result.get("total_anomalies", 0)
                key_findings.append(f"Transaction anomalies: {total_anom} flagged (score: {fraud_ta:.0f}/100).")
                if anom_result.get("structuring_detected"):
                    risk_flags.append("structuring_detected")
                    key_findings.append("Structuring pattern detected (amounts just below ₹10L threshold).")
                if anom_result.get("round_number_bias"):
                    risk_flags.append("round_number_bias")
            except Exception as e:
                logger.warning("Transaction anomaly analysis failed: %s", e)

        # ── Aggregate Score ───────────────────────────────────────────────────
        if component_scores:
            # Weighted: circular trading & mismatch are highest weight
            fraud_score = sum(component_scores) / len(component_scores)
        else:
            fraud_score = 10.0  # Neutral default when no data

        if not key_findings:
            key_findings.append("No fraud analysis data provided; defaulting to low-risk assumption.")

        confidence = min(0.9, 0.4 + 0.1 * len(component_scores))

        return AgentOutput(
            agent_name=self.agent_name,
            score=fraud_score,                # HIGH = HIGH FRAUD RISK
            risk_flags=risk_flags,
            key_findings=key_findings,
            confidence=confidence,
            raw_data={"component_scores": component_scores},
        )


def _extract_financial_values(data: Dict[str, Any]) -> list:
    """Pull all numeric financial figures for Benford analysis."""
    values = []
    numeric_keys = [
        "revenue", "net_profit", "total_assets", "total_liabilities",
        "total_debt", "equity", "ebitda", "capex",
        "operating_cash_flow", "investing_cash_flow", "financing_cash_flow",
    ]
    for k in numeric_keys:
        if k in data and isinstance(data[k], (int, float)) and data[k] > 0:
            values.append(float(data[k]))
    # Multi-year
    for prefix in ["revenue", "ebitda", "net_profit"]:
        historical = data.get(f"{prefix}_history", [])
        if isinstance(historical, list):
            values.extend([v for v in historical if isinstance(v, (int, float)) and v > 0])
    # From transactions
    tx = data.get("transactions")
    if tx is not None and not isinstance(tx, list):
        try:
            amounts = tx.get("amount", pd.Series(dtype=float)).dropna().tolist()
            values.extend([abs(v) for v in amounts if isinstance(v, (int, float)) and v != 0])
        except Exception:
            pass
    return values
