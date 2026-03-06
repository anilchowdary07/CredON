"""
financial_health_agent.py – Agent 1: Financial Health Analysis

Analyses core financial strength using balance sheet and P&L data.
Outputs a financial health score and key findings.
"""
from __future__ import annotations

import logging
from typing import Any, Dict

from agents.base_agent import BaseAgent, AgentOutput
from financial.ratio_calculator import compute_all_ratios

logger = logging.getLogger(__name__)


class FinancialHealthAgent(BaseAgent):
    """
    Agent 1 – Financial Health

    Analyses:
      - Revenue growth rate (CAGR)
      - Debt-to-Equity Ratio
      - Operating Margin
      - Interest Coverage Ratio
      - Return on Equity / Return on Assets
      - Net Profit Margin
      - EBITDA Margin
    """

    agent_name = "financial_health_agent"

    def analyse(self, data: Dict[str, Any]) -> AgentOutput:
        financials = data.get("financials", data)  # Allow flat or nested input

        # Compute all financial ratios
        ratio_results = compute_all_ratios(financials)
        ratios = ratio_results.get("ratios", {})
        health_score = ratio_results.get("health_score", 50.0)

        risk_flags = []
        key_findings = []

        # ── Revenue Growth ─────────────────────────────────────────────────────
        revenues = data.get("revenues", [])
        if len(revenues) >= 2:
            r0, r1 = revenues[-2], revenues[-1]
            if r0 and r0 > 0:
                yoy_growth = (r1 - r0) / r0 * 100
                if yoy_growth < 0:
                    risk_flags.append("declining_revenue")
                    key_findings.append(f"Revenue declined {abs(yoy_growth):.1f}% YoY – trend reversal needed.")
                elif yoy_growth < 5:
                    key_findings.append(f"Slow revenue growth: {yoy_growth:.1f}% YoY.")
                else:
                    key_findings.append(f"Revenue growing at {yoy_growth:.1f}% YoY.")
        elif financials.get("revenue"):
            key_findings.append(f"Revenue: ₹{financials['revenue']:,.0f}.")

        # ── D/E Ratio ─────────────────────────────────────────────────────────
        de_ratio = ratios.get("debt_to_equity", {})
        if de_ratio:
            val = de_ratio.get("value", 0)
            grade = de_ratio.get("grade")
            key_findings.append(f"D/E Ratio: {val:.2f} ({grade}).")
            if grade == "POOR":
                risk_flags.append("high_leverage")
                key_findings.append("High leverage increases financial risk and limits debt headroom.")

        # ── Operating Margin ───────────────────────────────────────────────────
        op_margin = ratios.get("operating_margin", {})
        if op_margin:
            val = op_margin.get("value", 0)
            grade = op_margin.get("grade")
            key_findings.append(f"Operating Margin: {val:.1f}% ({grade}).")
            if grade == "POOR":
                risk_flags.append("poor_operating_margin")

        # ── Interest Coverage ──────────────────────────────────────────────────
        icr = ratios.get("interest_coverage", {})
        if icr:
            val = icr.get("value", 0)
            grade = icr.get("grade")
            key_findings.append(f"Interest Coverage: {val:.2f}x ({grade}).")
            if grade == "POOR" or val < 1.5:
                risk_flags.append("low_interest_coverage")
                key_findings.append("Company may struggle to service interest from operating profits.")

        # ── EBITDA Margin ──────────────────────────────────────────────────────
        ebitda_m = ratios.get("ebitda_margin", {})
        if ebitda_m:
            val = ebitda_m.get("value", 0)
            key_findings.append(f"EBITDA Margin: {val:.1f}%.")

        # ── ROE / ROA ──────────────────────────────────────────────────────────
        roe = ratios.get("return_on_equity", {})
        if roe:
            val = roe.get("value", 0)
            grade = roe.get("grade")
            key_findings.append(f"Return on Equity: {val:.1f}% ({grade}).")
            if grade == "POOR":
                risk_flags.append("poor_roe")

        # ── Poor ratio summary ─────────────────────────────────────────────────
        poor_ratios = ratio_results.get("poor_ratios", [])
        if poor_ratios:
            key_findings.append(
                f"Below-benchmark ratios: {', '.join(poor_ratios)}."
            )

        # ── Auditor qualification ──────────────────────────────────────────────
        if data.get("qualified_audit_report"):
            risk_flags.append("qualified_audit_report")
            key_findings.append("Statutory auditor has issued a qualified/adverse opinion.")
            health_score = max(0, health_score - 15)

        # ── Profitability trend ────────────────────────────────────────────────
        net_profits = data.get("net_profits", [])
        if len(net_profits) >= 2:
            if net_profits[-1] < net_profits[-2]:
                risk_flags.append("declining_profitability")
                key_findings.append("Profitability declining – deteriorating trend.")

        profitability_trend = (
            "IMPROVING" if (net_profits and len(net_profits) >= 2 and net_profits[-1] > net_profits[-2])
            else "DECLINING" if (net_profits and len(net_profits) >= 2 and net_profits[-1] < net_profits[-2])
            else "STABLE"
        )

        leverage_risk = (
            "HIGH" if de_ratio.get("grade") == "POOR"
            else "MEDIUM" if de_ratio.get("grade") == "ACCEPTABLE"
            else "LOW"
        )

        if not key_findings:
            key_findings.append("Insufficient financial data to complete full ratio analysis.")

        confidence = min(0.95, 0.5 + 0.05 * ratio_results.get("total_ratios_computed", 0))

        return AgentOutput(
            agent_name=self.agent_name,
            score=health_score,
            risk_flags=risk_flags,
            key_findings=key_findings,
            confidence=confidence,
            raw_data={
                "ratios": ratios,
                "total_ratios_computed": ratio_results.get("total_ratios_computed", 0),
                "profitability_trend": profitability_trend,
                "leverage_risk": leverage_risk,
                "poor_ratios": poor_ratios,
                "good_ratios": ratio_results.get("good_ratios", []),
            },
        )
