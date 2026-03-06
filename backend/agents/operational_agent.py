"""
operational_agent.py – Agent 7: Operational & Collateral Risk

Evaluates capacity utilisation, collateral adequacy, and
customer/supplier concentration risks.
"""
from __future__ import annotations

import logging
from typing import Any, Dict

from agents.base_agent import BaseAgent, AgentOutput
from operations.capacity_analysis import compute_capacity_utilisation, assess_capacity_risk
from operations.collateral_scoring import compute_collateral_score
from operations.customer_concentration import analyse_customer_concentration, analyse_supplier_concentration

logger = logging.getLogger(__name__)


class OperationalAgent(BaseAgent):

    agent_name = "operational_agent"

    def analyse(self, data: Dict[str, Any]) -> AgentOutput:
        risk_flags: list[str] = []
        key_findings: list[str] = []
        component_scores: list[float] = []

        # ── 1. Capacity Utilisation ───────────────────────────────────────────
        installed_capacity = data.get("installed_capacity")
        actual_capacity = data.get("actual_capacity") or data.get("capacity_utilised")
        if installed_capacity and actual_capacity:
            try:
                cap_result = compute_capacity_utilisation(installed_capacity, actual_capacity)
                util_pct = cap_result.get("utilisation_pct", 0)
                cap_risk = assess_capacity_risk(util_pct)
                cap_score = cap_risk.get("score", 50.0)
                component_scores.append(cap_score)

                key_findings.append(
                    f"Capacity utilisation: {util_pct:.1f}% "
                    f"({cap_risk.get('grade', 'MODERATE')})."
                )
                if util_pct < 50:
                    risk_flags.append("low_capacity_utilisation")
                    key_findings.append("Capacity utilisation below 50% — idle assets signal demand risk.")
                elif util_pct > 95:
                    risk_flags.append("capacity_constrained")
                    key_findings.append("Near-full capacity — growth may require significant capex.")
            except Exception as e:
                logger.warning("Capacity analysis failed: %s", e)

        # ── 2. Collateral Scoring ─────────────────────────────────────────────
        collaterals = data.get("collaterals", [])
        loan_amount = data.get("loan_amount", 0)
        if collaterals and loan_amount:
            try:
                col_result = compute_collateral_score(collaterals, loan_amount)
                col_score = col_result.get("collateral_score", 0.0)
                ltv = col_result.get("ltv_ratio", 0.0)
                component_scores.append(col_score)

                key_findings.append(
                    f"Collateral LTV: {ltv:.1f}% "
                    f"(collateral score: {col_score:.0f}/100)."
                )
                if ltv > 85:
                    risk_flags.append("high_ltv_ratio")
                    key_findings.append("LTV > 85% — collateral cover is tight.")
                if col_result.get("collateral_shortfall"):
                    risk_flags.append("collateral_shortfall")
                    key_findings.append("Collateral value insufficient for proposed loan amount.")
            except Exception as e:
                logger.warning("Collateral scoring failed: %s", e)

        # ── 3. Customer Concentration ─────────────────────────────────────────
        customers = data.get("customers", [])
        if customers:
            try:
                cust_result = analyse_customer_concentration(customers)
                hhi = cust_result.get("hhi", 0)
                top1_pct = cust_result.get("top1_pct", 0)
                risk_level = cust_result.get("risk_level", "LOW")
                component_scores.append(cust_result.get("score", 50.0))

                key_findings.append(
                    f"Customer concentration: top customer {top1_pct:.1f}% "
                    f"(HHI {hhi:.0f}, {risk_level})."
                )
                if risk_level in ("HIGH", "CRITICAL"):
                    risk_flags.append("high_customer_concentration")
            except Exception as e:
                logger.warning("Customer concentration analysis failed: %s", e)

        # ── 4. Supplier Concentration ─────────────────────────────────────────
        suppliers = data.get("suppliers", [])
        if suppliers:
            try:
                supp_result = analyse_supplier_concentration(suppliers)
                if supp_result.get("risk_level") in ("HIGH", "CRITICAL"):
                    risk_flags.append("high_supplier_concentration")
                    key_findings.append(
                        f"Supplier concentration risk: {supp_result.get('risk_level')} "
                        f"(top supplier {supp_result.get('top1_pct', 0):.1f}%)."
                    )
                component_scores.append(supp_result.get("score", 60.0))
            except Exception as e:
                logger.warning("Supplier concentration analysis failed: %s", e)

        # ── Aggregate ─────────────────────────────────────────────────────────
        score = sum(component_scores) / len(component_scores) if component_scores else 60.0

        if not key_findings:
            key_findings.append("Operational data not provided; moderate risk assumed.")

        confidence = 0.45 + 0.1 * len(component_scores)

        return AgentOutput(
            agent_name=self.agent_name,
            score=score,
            risk_flags=risk_flags,
            key_findings=key_findings,
            confidence=confidence,
            raw_data={"component_scores": component_scores},
        )
