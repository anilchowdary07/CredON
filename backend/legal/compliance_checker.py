"""
compliance_checker.py – Regulatory compliance verification.

Checks for RBI, GST, MCA, SEBI, and other regulatory compliance gaps.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


# Compliance item registry – each item carries a weight (1-10)
COMPLIANCE_ITEMS = {
    "gst_registration": {"description": "GST registration active", "weight": 5, "mandatory": True},
    "gst_returns_filed": {"description": "GST returns filed on time (< 3 missed)", "weight": 4, "mandatory": True},
    "income_tax_filed": {"description": "Income tax returns filed for last 3 years", "weight": 5, "mandatory": True},
    "mca_roc_filing": {"description": "MCA annual ROC filings up to date", "weight": 4, "mandatory": True},
    "annual_report_filed": {"description": "Annual report submitted to ROC", "weight": 3, "mandatory": False},
    "cibil_no_default": {"description": "No defaults in CIBIL commercial report", "weight": 8, "mandatory": False},
    "rbi_defaulter_list": {"description": "Not on RBI wilful defaulter list", "weight": 10, "mandatory": False},
    "epf_esi_compliant": {"description": "EPF/ESI contributions up to date", "weight": 3, "mandatory": False},
    "statutory_auditor": {"description": "Statutory auditor appointed and reports clean", "weight": 4, "mandatory": False},
    "factory_license":  {"description": "Factory Act license valid (if manufacturing)", "weight": 3, "mandatory": False},
    "environment_clearance": {"description": "Environment clearance obtained", "weight": 3, "mandatory": False},
    "fema_compliance": {"description": "FEMA compliance (if foreign transactions)", "weight": 3, "mandatory": False},
}


def check_compliance(
    compliance_data: Dict[str, bool],
    sector: str = "general",
) -> Dict[str, Any]:
    """
    Evaluate compliance based on a dict of {item_key: is_compliant (bool)}.

    Items not present in compliance_data are treated as UNKNOWN (neutral).

    Returns:
        {
          total_items_checked, compliant_count, non_compliant_count,
          mandatory_violations, compliance_score (0-100),
          risk_level, findings
        }
    """
    compliant = []
    non_compliant = []
    unknown = []
    mandatory_violations = []
    findings = []

    for item_key, item_meta in COMPLIANCE_ITEMS.items():
        status = compliance_data.get(item_key)
        if status is True:
            compliant.append(item_key)
        elif status is False:
            non_compliant.append(item_key)
            if item_meta["mandatory"]:
                mandatory_violations.append(item_key)
                findings.append(
                    f"MANDATORY VIOLATION: {item_meta['description']}."
                )
            else:
                findings.append(
                    f"Non-compliant: {item_meta['description']}."
                )
        else:
            unknown.append(item_key)

    # Weighted penalty for non-compliance
    total_penalty = 0
    for item_key in non_compliant:
        total_penalty += COMPLIANCE_ITEMS[item_key]["weight"]

    # Mandatory violations add extra penalty
    mandatory_penalty = len(mandatory_violations) * 15

    compliance_score = max(0, 100 - total_penalty * 3 - mandatory_penalty)

    risk_level = (
        "CRITICAL" if mandatory_violations or compliance_score < 30
        else "HIGH" if compliance_score < 55
        else "MEDIUM" if compliance_score < 75
        else "LOW"
    )

    # Positive finding
    if not non_compliant:
        findings.append("All checked items are compliant – strong regulatory standing.")

    return {
        "total_items_checked": len(compliance_data),
        "compliant_count": len(compliant),
        "non_compliant_count": len(non_compliant),
        "unknown_count": len(unknown),
        "mandatory_violations": mandatory_violations,
        "has_mandatory_violations": bool(mandatory_violations),
        "compliance_score": round(compliance_score, 1),
        "risk_level": risk_level,
        "findings": findings,
        "compliant_items": compliant,
        "non_compliant_items": non_compliant,
    }


def extract_compliance_from_text(text: str) -> Dict[str, Optional[bool]]:
    """
    Heuristically extract compliance signals from document text.
    Returns {compliance_key: True/False/None} based on keyword matching.
    """
    lower = text.lower()
    result: Dict[str, Optional[bool]] = {}

    # GST registration
    if "gst" in lower or "gstin" in lower:
        result["gst_registration"] = "cancelled" not in lower and "inactive" not in lower

    # GST returns
    if "gst return" in lower or "gstr" in lower:
        result["gst_returns_filed"] = "not filed" not in lower and "pending" not in lower

    # Income tax
    if "income tax return" in lower or "itr" in lower:
        result["income_tax_filed"] = "not filed" not in lower

    # ROC / MCA filing
    if "roc filing" in lower or "annual return" in lower:
        result["mca_roc_filing"] = "defaulted" not in lower

    # RBI defaulter
    if "wilful defaulter" in lower or "rbi defaulter" in lower:
        result["rbi_defaulter_list"] = False  # Mentioned = red flag

    # Auditor qualifications
    if "qualified opinion" in lower or "adverse opinion" in lower:
        result["statutory_auditor"] = False
    elif "unqualified opinion" in lower or "clean report" in lower:
        result["statutory_auditor"] = True

    return result
