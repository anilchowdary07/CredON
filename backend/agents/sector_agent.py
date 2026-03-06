"""
sector_agent.py – Agent 6: Sector & Macroeconomic Risk

Evaluates sector-specific credit risk, benchmark comparison, and macro headwinds.
"""
from __future__ import annotations

import logging
from typing import Any, Dict

from agents.base_agent import BaseAgent, AgentOutput
from sector.sector_risk_model import compute_full_sector_risk
from sector.macro_analysis import get_macro_environment, compute_interest_rate_sensitivity, assess_forex_risk

logger = logging.getLogger(__name__)


class SectorAgent(BaseAgent):

    agent_name = "sector_agent"

    def analyse(self, data: Dict[str, Any]) -> AgentOutput:
        risk_flags: list[str] = []
        key_findings: list[str] = []
        component_scores: list[float] = []

        sector = data.get("sector", "default")
        financials = {k: data.get(k) for k in [
            "revenue", "net_profit", "total_assets", "total_debt", "equity",
            "ebitda", "operating_margin", "debt_to_equity",
        ] if data.get(k) is not None}

        # ── 1. Sector Risk Model ──────────────────────────────────────────────
        try:
            sector_result = compute_full_sector_risk(sector, financials, data.get("context", {}))
            sector_score = sector_result.get("sector_risk_score", 50.0)
            component_scores.append(100 - sector_score)

            key_findings.append(
                f"Sector: {sector_result.get('sector', sector)} — "
                f"risk score {sector_score:.0f}/100 "
                f"({sector_result.get('risk_level', 'MODERATE')})."
            )
            benchmark_vs = sector_result.get("vs_benchmark", {})
            if benchmark_vs.get("margin_below_sector"):
                risk_flags.append("margin_below_sector_avg")
                key_findings.append("Net margin below sector average.")
            if benchmark_vs.get("de_above_sector"):
                risk_flags.append("leverage_above_sector")
                key_findings.append("Debt/Equity ratio above sector average — elevated leverage.")
            if sector_result.get("regulatory_risk", "LOW") in ("HIGH", "CRITICAL"):
                risk_flags.append("high_regulatory_risk")
            if sector_result.get("commodity_risk", "LOW") in ("HIGH", "CRITICAL"):
                risk_flags.append("high_commodity_risk")
        except Exception as e:
            logger.warning("Sector risk model failed: %s", e)
            component_scores.append(60.0)

        # ── 2. Macro Environment ──────────────────────────────────────────────
        try:
            macro = get_macro_environment()
            gdp_growth = macro.get("gdp_growth_pct", 6.5)
            repo_rate = macro.get("repo_rate_pct", 6.25)
            npa_ratio = macro.get("gross_npa_pct", 3.1)
            key_findings.append(
                f"Macro: GDP {gdp_growth}%, Repo {repo_rate}%, Gross NPA {npa_ratio}%."
            )
            if gdp_growth < 5.0:
                risk_flags.append("low_gdp_growth")
            if npa_ratio > 5.0:
                risk_flags.append("high_banking_sector_npa")

            # Interest rate sensitivity
            loan_amount = data.get("loan_amount", 0)
            if loan_amount:
                ir_sensitivity = compute_interest_rate_sensitivity(
                    loan_amount, data.get("tenure_months", 60)
                )
                sensitivity_level = ir_sensitivity.get("emi_change_pct_per_100bps", 0)
                key_findings.append(f"Interest rate sensitivity: {sensitivity_level:.2f}% EMI change per 100bps.")
        except Exception as e:
            logger.warning("Macro analysis failed: %s", e)

        # ── 3. Forex / Export Exposure ────────────────────────────────────────
        forex_exposure = data.get("forex_exposure_pct", 0)
        if forex_exposure > 0:
            try:
                fx_result = assess_forex_risk(forex_exposure)
                fx_risk = fx_result.get("risk_level", "LOW")
                key_findings.append(f"Forex exposure: {forex_exposure:.1f}% of revenue ({fx_risk} risk).")
                if fx_risk in ("HIGH", "CRITICAL"):
                    risk_flags.append("high_forex_exposure")
                    component_scores.append(40.0)
                else:
                    component_scores.append(70.0)
            except Exception as e:
                logger.warning("Forex risk assessment failed: %s", e)

        # ── Aggregate ─────────────────────────────────────────────────────────
        score = sum(component_scores) / len(component_scores) if component_scores else 65.0

        if not key_findings:
            key_findings.append(f"Sector '{sector}' risk assessed with default benchmarks.")

        confidence = 0.6

        return AgentOutput(
            agent_name=self.agent_name,
            score=score,
            risk_flags=risk_flags,
            key_findings=key_findings,
            confidence=confidence,
            raw_data={"sector": sector, "component_scores": component_scores},
        )
