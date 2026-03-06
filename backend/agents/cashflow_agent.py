"""
cashflow_agent.py – Agent 2: Cash Flow Intelligence

Evaluates liquidity, DSCR, and repayment capacity.
"""
from __future__ import annotations

import logging
from typing import Any, Dict

from agents.base_agent import BaseAgent, AgentOutput
from financial.cashflow_analysis import analyse_cash_flows
from financial.working_capital import analyse_working_capital

logger = logging.getLogger(__name__)


class CashFlowAgent(BaseAgent):

    agent_name = "cashflow_agent"

    def analyse(self, data: Dict[str, Any]) -> AgentOutput:
        cf_results = analyse_cash_flows(data)
        wc_results = analyse_working_capital(data)

        score = cf_results.get("cash_flow_score", 50.0)
        # Blend with working capital score
        wc_score = wc_results.get("working_capital_score", 50.0)
        blended_score = score * 0.65 + wc_score * 0.35

        risk_flags = []
        key_findings = []

        # ── DSCR ──────────────────────────────────────────────────────────────
        dscr = cf_results.get("dscr", {})
        if dscr:
            dscr_val = dscr.get("dscr", 0)
            grade = dscr.get("grade", "")
            key_findings.append(f"DSCR: {dscr_val:.2f}x ({grade}).")
            if not dscr.get("meets_bank_benchmark"):
                risk_flags.append("dscr_below_benchmark")
                key_findings.append("DSCR below 1.25x – does not meet RBI minimum benchmark.")
                blended_score = max(0, blended_score - 15)

        # ── Free Cash Flow ─────────────────────────────────────────────────────
        fcf = cf_results.get("free_cash_flow", {})
        if fcf:
            fcf_val = fcf.get("free_cash_flow", 0)
            key_findings.append(
                f"Free Cash Flow: ₹{fcf_val:,.0f} "
                f"({'positive' if fcf_val >= 0 else 'negative'})."
            )
            if not fcf.get("is_positive"):
                risk_flags.append("negative_free_cash_flow")
                blended_score = max(0, blended_score - 10)

        # ── Cash Flow Stability ────────────────────────────────────────────────
        stability = cf_results.get("stability", {})
        if stability:
            stab_score = stability.get("stability_score", 50)
            key_findings.append(f"Cash Flow Stability Score: {stab_score:.0f}/100.")
            if stab_score < 40:
                risk_flags.append("volatile_cash_flows")
                key_findings.append("High volatility in monthly cash flows – repayment risk.")

        # ── Bank Balance Analysis ─────────────────────────────────────────────
        balance_vol = cf_results.get("balance_volatility", {})
        if balance_vol:
            avg_bal = balance_vol.get("avg_balance", 0)
            key_findings.append(f"Average bank balance: ₹{avg_bal:,.0f}.")
            if balance_vol.get("low_balance_flag"):
                risk_flags.append("negative_bank_balance")
                key_findings.append("Negative balance periods detected – serious liquidity concern.")
                blended_score = max(0, blended_score - 20)

        # ── Revenue Trend ──────────────────────────────────────────────────────
        rev_trend = cf_results.get("revenue_trend", {})
        if rev_trend and rev_trend.get("trend"):
            trend = rev_trend["trend"]
            cagr = rev_trend.get("cagr")
            msg = f"Revenue trend: {trend}"
            if cagr is not None:
                msg += f" (CAGR: {cagr:.1f}%)"
            key_findings.append(msg + ".")
            if trend == "DECLINING":
                risk_flags.append("declining_revenue_trend")

        # ── Working Capital ────────────────────────────────────────────────────
        ccc = wc_results.get("ccc", {})
        if ccc:
            ccc_val = ccc.get("ccc_days", 0)
            key_findings.append(f"Cash Conversion Cycle: {ccc_val:.0f} days ({ccc.get('grade', '')}).")
            if ccc_val > 90:
                risk_flags.append("high_working_capital_cycle")

        nwc = wc_results.get("nwc", {})
        if nwc and not nwc.get("is_positive"):
            risk_flags.append("negative_working_capital")
            key_findings.append("Negative Net Working Capital – current liabilities exceed current assets.")
            blended_score = max(0, blended_score - 15)

        repayment_capacity = cf_results.get("repayment_capacity", "MODERATE")

        if not key_findings:
            key_findings.append("Insufficient cash flow data provided.")

        confidence = 0.7 if dscr else 0.45

        return AgentOutput(
            agent_name=self.agent_name,
            score=blended_score,
            risk_flags=risk_flags,
            key_findings=key_findings,
            confidence=confidence,
            raw_data={
                "cash_flow_analysis": cf_results,
                "working_capital_analysis": wc_results,
                "repayment_capacity": repayment_capacity,
            },
        )
