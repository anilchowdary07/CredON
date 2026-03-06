"""
cam_generator.py – Credit Appraisal Memorandum Generator

Produces a structured CAM document with 9 standard sections used in Indian banking.
Optionally polishes the text via LLM (Ollama) when LLM_ENABLED=true.
Falls back cleanly to template-based text on CPU-only machines.
"""
from __future__ import annotations

import datetime
import logging
from typing import Any, Dict, List, Optional

import httpx

from config import LLM_ENABLED, OLLAMA_BASE_URL, LLM_MODEL

logger = logging.getLogger(__name__)


def generate_cam(
    company_data: Dict[str, Any],
    agent_outputs: Dict[str, Any],
    committee_report: Dict[str, Any],
    job_id: str = "",
) -> Dict[str, Any]:
    """
    Generate a full Credit Appraisal Memorandum.

    Returns
    -------
    {
        "title": str,
        "date": str,
        "sections": [{"heading": str, "content": str}, ...]
    }
    """
    date_str = datetime.datetime.utcnow().strftime("%d %B %Y")
    company = company_data.get("company_name", "N/A")
    loan_amount = company_data.get("loan_amount", 0)
    sector = company_data.get("sector", "N/A")
    decision = committee_report.get("decision", "PENDING")
    score = committee_report.get("composite_score", 0)
    loan_struct = committee_report.get("loan_structure", {})
    sub_scores = committee_report.get("sub_scores", {})
    conditions = committee_report.get("conditions", [])
    all_flags = committee_report.get("all_risk_flags", [])

    sections = [
        _section_executive_summary(company, decision, score, loan_amount, loan_struct, date_str),
        _section_company_overview(company_data),
        _section_management(company_data, agent_outputs.get("governance_agent")),
        _section_financial_analysis(company_data, agent_outputs.get("financial_health_agent"),
                                    agent_outputs.get("cashflow_agent")),
        _section_sector_outlook(sector, agent_outputs.get("sector_agent")),
        _section_risk_assessment(all_flags, sub_scores, committee_report),
        _section_collateral(company_data, agent_outputs.get("operational_agent")),
        _section_loan_structure(loan_struct, conditions),
        _section_recommendation(decision, score, loan_struct, conditions, company),
    ]

    cam = {
        "title": f"Credit Appraisal Memorandum – {company}",
        "reference": job_id or f"CAM-{datetime.datetime.utcnow().strftime('%Y%m%d')}",
        "date": date_str,
        "company": company,
        "decision": decision,
        "composite_score": score,
        "sections": sections,
    }

    # Optional LLM polish
    if LLM_ENABLED:
        cam = _llm_polish_cam(cam)

    return cam


# ─── Section Builders ─────────────────────────────────────────────────────────

def _section_executive_summary(company, decision, score, loan_amount, loan_struct, date):
    rate = loan_struct.get("interest_rate_pct", "N/A")
    limit = loan_struct.get("recommended_limit", loan_amount)
    content = (
        f"This Credit Appraisal Memorandum evaluates the credit proposal of {company} "
        f"dated {date}. The proposal is for a loan facility of ₹{_fmt(loan_amount)}. "
        f"Following a comprehensive review by the Intelli-Credit AI engine across seven "
        f"risk dimensions, the composite credit score of {score:.1f}/100 has been computed. "
        f"\n\n**Recommendation: {decision}**"
        f"\n- Proposed Limit: ₹{_fmt(limit)}"
        f"\n- Interest Rate: {rate}% per annum"
        f"\n- Credit Grade: {loan_struct.get('credit_grade', 'N/A')}"
    )
    return {"heading": "1. Executive Summary", "content": content}


def _section_company_overview(data: Dict[str, Any]):
    content_parts = [
        f"**Company Name**: {data.get('company_name', 'N/A')}",
        f"**CIN/PAN**: {data.get('pan', data.get('cin', 'N/A'))}",
        f"**GSTIN**: {data.get('gstin', 'N/A')}",
        f"**Sector**: {data.get('sector', 'N/A')}",
        f"**Year of Incorporation**: {data.get('incorporation_year', 'N/A')}",
        f"**Promoters**: {', '.join(data.get('promoters', [])) or 'N/A'}",
        f"**Auditor**: {data.get('auditor', 'N/A')}",
        "",
        "**Financial Snapshot (Latest Year)**",
        f"- Revenue: ₹{_fmt(data.get('revenue', 0))}",
        f"- EBITDA: ₹{_fmt(data.get('ebitda', 0))}",
        f"- Net Profit: ₹{_fmt(data.get('net_profit', 0))}",
        f"- Total Assets: ₹{_fmt(data.get('total_assets', 0))}",
        f"- Total Debt: ₹{_fmt(data.get('total_debt', 0))}",
        f"- Net Worth: ₹{_fmt(data.get('equity', 0))}",
    ]
    return {"heading": "2. Company Overview", "content": "\n".join(content_parts)}


def _section_management(data: Dict[str, Any], gov_output):
    promoters = data.get("promoters", [])
    findings = _get_findings(gov_output, 5)
    flags = _get_flags(gov_output)

    content_parts = [
        f"**Promoters / Directors**: {', '.join(promoters) or 'N/A'}",
        f"**Shareholding Pattern**: {data.get('shareholding_desc', 'As per MCA filings')}",
        f"**Governance Score**: {_get_score(gov_output):.0f}/100",
        "",
        "**Key Findings**",
    ] + [f"- {f}" for f in findings] + ([
        "",
        "**Risk Flags**",
    ] + [f"- ⚠ {_fmt_flag(fl)}" for fl in flags] if flags else [])
    return {"heading": "3. Management Evaluation", "content": "\n".join(content_parts)}


def _section_financial_analysis(data, fa_output, cf_output):
    fa_findings = _get_findings(fa_output, 5)
    cf_findings = _get_findings(cf_output, 5)
    content_parts = [
        f"**Financial Health Score**: {_get_score(fa_output):.0f}/100",
        f"**Cash Flow Score**: {_get_score(cf_output):.0f}/100",
        "",
        "**Ratio Analysis**",
        f"- Current Ratio: {data.get('current_ratio', 'N/A')}",
        f"- Debt/Equity: {data.get('debt_to_equity', 'N/A')}",
        f"- Operating Margin: {data.get('operating_margin', 'N/A')}%",
        f"- Net Margin: {data.get('net_profit_margin', 'N/A')}%",
        f"- Interest Coverage: {data.get('interest_coverage', 'N/A')}x",
        f"- DSCR: {data.get('dscr', 'N/A')}x",
        "",
        "**Financial Health Findings**",
    ] + [f"- {f}" for f in fa_findings] + [
        "",
        "**Cash Flow Findings**",
    ] + [f"- {f}" for f in cf_findings]
    return {"heading": "4. Financial Analysis", "content": "\n".join(content_parts)}


def _section_sector_outlook(sector, sector_output):
    findings = _get_findings(sector_output, 4)
    content_parts = [
        f"**Sector**: {sector}",
        f"**Sector Risk Score**: {_get_score(sector_output):.0f}/100",
        "",
        "**Outlook**",
    ] + [f"- {f}" for f in findings]
    if not findings:
        content_parts.append(f"- {sector} sector assessed with default benchmarks.")
    return {"heading": "5. Sector Outlook", "content": "\n".join(content_parts)}


def _section_risk_assessment(flags, sub_scores, committee_report):
    fraud_score = sub_scores.get("fraud_risk", 0)
    content_parts = [
        "**Risk Summary**",
        f"- Fraud Risk Score: {fraud_score:.0f}/100 ({'HIGH ⚠' if fraud_score > 30 else 'LOW ✓'})",
        "",
        "**Risk Flags Identified**",
    ]
    if flags:
        for flag in flags:
            sev = _flag_severity(flag)
            content_parts.append(f"- [{sev}] {_fmt_flag(flag)}")
    else:
        content_parts.append("- No material risk flags identified.")

    hard_blocks = committee_report.get("hard_blocks", [])
    if hard_blocks:
        content_parts += ["", "**Hard Block Conditions**"] + [f"- 🔴 {b}" for b in hard_blocks]
    return {"heading": "6. Risk Assessment", "content": "\n".join(content_parts)}


def _section_collateral(data, ops_output):
    collaterals = data.get("collaterals", [])
    findings = _get_findings(ops_output, 3)
    content_parts = [
        f"**Collateral Score**: {_get_score(ops_output):.0f}/100",
        "",
        "**Collaterals Offered**",
    ] + (
        [f"- {c.get('type', 'Unknown')}: ₹{_fmt(c.get('value', 0))} (haircut {c.get('haircut_pct', 0)}%)"
         for c in collaterals]
        if collaterals else ["- No collateral data provided."]
    ) + (["", "**Operational Findings**"] + [f"- {f}" for f in findings] if findings else [])
    return {"heading": "7. Collateral Review", "content": "\n".join(content_parts)}


def _section_loan_structure(loan_struct, conditions):
    content_parts = [
        f"**Requested Amount**: ₹{_fmt(loan_struct.get('requested_amount', 0))}",
        f"**Recommended Limit**: ₹{_fmt(loan_struct.get('recommended_limit', 0))}",
        f"**Interest Rate**: {loan_struct.get('interest_rate_pct', 'N/A')}% p.a.",
        f"  - Base Rate: {loan_struct.get('base_rate_pct', 10.5)}%",
        f"  - Risk Premium: {loan_struct.get('risk_premium_pct', 0)}%",
        f"**Tenure**: {loan_struct.get('tenure_months', 60)} months",
        f"**Estimated EMI**: ₹{_fmt(loan_struct.get('emi_estimate', 0))} p.m.",
        "",
        "**Conditions Precedent & Covenants**",
    ] + ([f"- {c}" for c in conditions] if conditions else ["- Standard covenants apply."])
    return {"heading": "8. Loan Structure", "content": "\n".join(content_parts)}


def _section_recommendation(decision, score, loan_struct, conditions, company):
    verdict_text = {
        "APPROVE": f"The credit facility is recommended for **APPROVAL** to {company}.",
        "CONDITIONAL_APPROVE": (
            f"The credit facility is recommended for **CONDITIONAL APPROVAL** to {company}, "
            "subject to satisfaction of all conditions listed in Section 8."
        ),
        "REJECT": (
            f"The credit facility for {company} is recommended for **REJECTION** based on "
            "material risk findings documented in this memorandum."
        ),
    }.get(decision, f"Decision: {decision}")

    content = (
        f"{verdict_text}\n\n"
        f"**Composite Credit Score**: {score:.1f}/100\n"
        f"**Credit Grade**: {loan_struct.get('credit_grade', 'N/A')}\n\n"
        "This appraisal has been generated by the Intelli-Credit AI engine "
        "and is subject to human review and approval by the Credit Committee."
    )
    return {"heading": "9. Final Recommendation", "content": content}


# ─── Optional LLM Polish ──────────────────────────────────────────────────────

def _llm_polish_cam(cam: Dict[str, Any]) -> Dict[str, Any]:
    """Use Ollama to polish CAM section content."""
    try:
        for section in cam["sections"]:
            prompt = (
                f"Rewrite the following Credit Appraisal Memorandum section "
                f"in formal banking language. Keep all numbers, facts, and bullet points. "
                f"Section: {section['heading']}\n\n{section['content']}"
            )
            resp = httpx.post(
                f"{OLLAMA_BASE_URL}/api/generate",
                json={"model": LLM_MODEL, "prompt": prompt, "stream": False},
                timeout=30,
            )
            if resp.status_code == 200:
                section["content"] = resp.json().get("response", section["content"])
    except Exception as e:
        logger.warning("LLM polish skipped: %s", e)
    return cam


# ── Helpers ───────────────────────────────────────────────────────────────────

def _fmt(value) -> str:
    try:
        v = float(value)
        if v >= 1e7:
            return f"₹{v/1e7:.2f} Cr"
        if v >= 1e5:
            return f"₹{v/1e5:.2f} L"
        return f"{v:,.0f}"
    except (TypeError, ValueError):
        return str(value)


def _get_findings(output, n: int = 3) -> List[str]:
    if output is None:
        return []
    return getattr(output, "key_findings", [])[:n]


def _get_flags(output) -> List[str]:
    if output is None:
        return []
    return getattr(output, "risk_flags", [])


def _get_score(output) -> float:
    if output is None:
        return 50.0
    return getattr(output, "score", 50.0)


def _fmt_flag(flag: str) -> str:
    return flag.replace("_", " ").title()


def _flag_severity(flag: str) -> str:
    critical = {"wilful_defaulter", "circular_trading_detected", "fraud_legal_flag", "nclt_proceedings"}
    high = {"dscr_below_benchmark", "gst_bank_mismatch_high", "negative_free_cash_flow",
            "high_promoter_concentration"}
    if flag in critical:
        return "CRITICAL"
    if flag in high:
        return "HIGH"
    return "MEDIUM"
