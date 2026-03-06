"""
committee_agent.py – Agent 8: Virtual Credit Committee

Aggregates all 7 specialist agent outputs into a final credit decision.
Applies AGENT_WEIGHTS from config, computes composite credit score, and
generates a structured credit recommendation.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from agents.base_agent import AgentOutput
from config import AGENT_WEIGHTS, RISK_THRESHOLDS, LOAN_PARAMS

logger = logging.getLogger(__name__)


def run_committee(agent_outputs: Dict[str, AgentOutput], loan_request: Dict[str, Any]) -> Dict[str, Any]:
    """
    Aggregate all agent outputs and produce a credit committee decision.

    Parameters
    ----------
    agent_outputs:
        dict keyed by agent_name → AgentOutput
    loan_request:
        dict with keys: loan_amount, tenure_months, purpose, company_name, etc.

    Returns
    -------
    Full committee report dict with decision, score, rationale, loan structure.
    """
    weights = AGENT_WEIGHTS

    # Pull key sub-scores
    fa_output = agent_outputs.get("financial_health_agent")
    cf_output = agent_outputs.get("cashflow_agent")
    fraud_output = agent_outputs.get("fraud_agent")
    gov_output = agent_outputs.get("governance_agent")
    legal_output = agent_outputs.get("legal_agent")
    sector_output = agent_outputs.get("sector_agent")
    ops_output = agent_outputs.get("operational_agent")

    def _score(output: Optional[AgentOutput]) -> float:
        return output.score if output else 60.0

    fa_score = _score(fa_output)
    cf_score = _score(cf_output)
    fraud_score = _score(fraud_output)   # HIGH fraud score = BAD
    gov_score = _score(gov_output)
    legal_score = _score(legal_output)
    sector_score = _score(sector_output)
    ops_score = _score(ops_output)

    # Fraud contribution is INVERTED (high fraud risk → lower composite)
    fraud_contribution = 100 - fraud_score

    composite = (
        fa_score * weights.get("financial_health", 0.30)
        + cf_score * weights.get("cash_flow", 0.20)
        + fraud_contribution * weights.get("fraud", 0.20)
        + gov_score * weights.get("governance", 0.10)
        + legal_score * weights.get("legal", 0.10)
        + sector_score * weights.get("sector", 0.05)
        + ops_score * weights.get("operational", 0.05)
    )

    # ── Hard-block conditions ─────────────────────────────────────────────────
    hard_block_reasons: List[str] = []
    all_flags = _collect_all_flags(agent_outputs)

    if "wilful_defaulter" in all_flags:
        hard_block_reasons.append("Entity classified as Wilful Defaulter — automatic rejection.")
    if fraud_score > 70:
        hard_block_reasons.append("Extremely high fraud risk detected — automatic rejection.")
    if "circular_trading_detected" in all_flags and fraud_score > 50:
        hard_block_reasons.append("Circular trading pattern found — automatic rejection.")
    if legal_score < 20:
        hard_block_reasons.append("Severe unresolved legal proceedings — automatic rejection.")

    # Fetch DSCR for loan sizing
    dscr_val = _get_dscr(cf_output)

    # Evaluate approval threshold
    min_score = RISK_THRESHOLDS.get("approve_min_score", 65)
    max_fraud = RISK_THRESHOLDS.get("approve_max_fraud", 30)
    min_dscr = RISK_THRESHOLDS.get("dscr_min", 1.25)

    dscr_ok = dscr_val >= min_dscr if dscr_val > 0 else True  # if no DSCR data, don't hard-block

    if hard_block_reasons:
        approved = False
    else:
        approved = (composite >= min_score) and (fraud_score <= max_fraud) and dscr_ok

    # ── Risk Grade ────────────────────────────────────────────────────────────
    grade = _composite_to_grade(composite)

    # ── Loan Structuring ──────────────────────────────────────────────────────
    loan_amount = loan_request.get("loan_amount", 0)
    tenure_months = loan_request.get("tenure_months", 60)

    base_rate = LOAN_PARAMS.get("base_rate", 10.5)
    risk_premium = _compute_risk_premium(composite, fraud_score)
    interest_rate = round(base_rate + risk_premium, 2)

    recommended_loan_limit = _compute_loan_limit(
        composite, dscr_val, loan_amount, cf_output
    )

    loan_structure = {
        "requested_amount": loan_amount,
        "recommended_limit": recommended_loan_limit,
        "interest_rate_pct": interest_rate,
        "base_rate_pct": base_rate,
        "risk_premium_pct": risk_premium,
        "tenure_months": tenure_months,
        "emi_estimate": _compute_emi(recommended_loan_limit, interest_rate, tenure_months),
    }

    # ── Conditions & Covenants ────────────────────────────────────────────────
    conditions = _generate_conditions(all_flags, composite, dscr_val, fraud_score)

    # ── Build Decision ────────────────────────────────────────────────────────
    decision = "APPROVE" if approved else "REJECT"
    if approved and composite < 72:
        decision = "CONDITIONAL_APPROVE"

    reasons = _build_reasons(agent_outputs, hard_block_reasons, composite, fraud_score, dscr_val)

    return {
        "decision": decision,
        "credit_grade": grade,
        "composite_score": round(composite, 2),
        "sub_scores": {
            "financial_health": round(fa_score, 2),
            "cash_flow": round(cf_score, 2),
            "fraud_risk": round(fraud_score, 2),  # Higher = worse
            "governance": round(gov_score, 2),
            "legal": round(legal_score, 2),
            "sector": round(sector_score, 2),
            "operational": round(ops_score, 2),
        },
        "loan_structure": loan_structure,
        "conditions": conditions,
        "all_risk_flags": all_flags,
        "hard_blocks": hard_block_reasons,
        "reasons": reasons,
        "confidence": _aggregate_confidence(agent_outputs),
    }


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _collect_all_flags(outputs: Dict[str, AgentOutput]) -> List[str]:
    flags = []
    for o in outputs.values():
        if o:
            flags.extend(o.risk_flags)
    return list(set(flags))


def _get_dscr(cf_output: Optional[AgentOutput]) -> float:
    if not cf_output or not cf_output.raw_data:
        return 0.0
    cfr = cf_output.raw_data.get("cash_flow_analysis", {})
    return cfr.get("dscr", {}).get("dscr", 0.0)


def _composite_to_grade(score: float) -> str:
    if score >= 85:
        return "AAA"
    if score >= 78:
        return "AA"
    if score >= 72:
        return "A"
    if score >= 65:
        return "BBB"
    if score >= 55:
        return "BB"
    if score >= 45:
        return "B"
    return "C"


def _compute_risk_premium(composite: float, fraud_score: float) -> float:
    base_premium = max(0, (100 - composite) / 100 * 4.0)
    fraud_premium = max(0, (fraud_score / 100) * 1.0)
    return round(min(base_premium + fraud_premium, LOAN_PARAMS.get("risk_premium_max", 5.0)), 2)


def _compute_loan_limit(composite: float, dscr: float, requested: float, cf_output) -> float:
    if requested <= 0:
        return 0.0
    # Scale by composite score
    score_factor = composite / 100
    # If DSCR available, use it to cap loan
    limit = requested * score_factor
    if dscr > 0:
        dscr_cap_factor = min(1.0, dscr / 2.0)
        limit = min(limit, requested * dscr_cap_factor * 1.2)
    return round(max(LOAN_PARAMS.get("min_loan_amount", 1_000_000), limit), 0)


def _compute_emi(principal: float, rate_pct: float, months: int) -> float:
    if principal <= 0 or months <= 0:
        return 0.0
    r = rate_pct / 100 / 12
    if r == 0:
        return principal / months
    return round(principal * r * (1 + r) ** months / ((1 + r) ** months - 1), 2)


def _generate_conditions(flags: List[str], score: float, dscr: float, fraud: float) -> List[str]:
    conditions = []
    if score < 75:
        conditions.append("Quarterly financial statements to be submitted for monitoring.")
    if dscr < 1.5:
        conditions.append("DSCR to be maintained above 1.25x; breach triggers review.")
    if "high_customer_concentration" in flags:
        conditions.append("Borrower must reduce top-customer exposure to < 30% within 24 months.")
    if "gst_bank_mismatch_high" in flags:
        conditions.append("GST filings to be reconciled and certified by CA before first disbursement.")
    if fraud > 20:
        conditions.append("Third-party forensic audit required before disbursement.")
    if "rpt_promoter_entities" in flags:
        conditions.append("All RPTs to be disclosed and board-approved; independent director sign-off required.")
    if "high_ltv_ratio" in flags:
        conditions.append("Additional collateral / margin deposit required to bring LTV below 75%.")
    return conditions


def _build_reasons(
    outputs: Dict[str, AgentOutput],
    hard_blocks: List[str],
    score: float,
    fraud: float,
    dscr: float,
) -> List[str]:
    reasons = list(hard_blocks)
    if not hard_blocks:
        if score >= 65:
            reasons.append(f"Composite credit score {score:.1f}/100 meets approval threshold.")
        else:
            reasons.append(f"Composite credit score {score:.1f}/100 below minimum threshold of 65.")
        if fraud > 30:
            reasons.append(f"Fraud risk score {fraud:.1f}/100 exceeds limit of 30.")
        if dscr > 0 and dscr < 1.25:
            reasons.append(f"DSCR {dscr:.2f}x below minimum required 1.25x.")
    # Top findings from each agent
    for name, o in outputs.items():
        if o and o.key_findings:
            reasons.append(f"[{name}] {o.key_findings[0]}")
    return reasons[:15]


def _aggregate_confidence(outputs: Dict[str, AgentOutput]) -> float:
    confidences = [o.confidence for o in outputs.values() if o]
    return round(sum(confidences) / len(confidences), 3) if confidences else 0.5
