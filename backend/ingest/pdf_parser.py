"""
pdf_parser.py – Multi-strategy PDF text and data extractor.

Uses PyMuPDF (fitz) as primary, pdfplumber as fallback.
Returns a structured dict that downstream agents consume.
"""
from __future__ import annotations

import re
import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# ── Optional heavy imports ─────────────────────────────────────────────────────
try:
    import fitz  # PyMuPDF
    FITZ_AVAILABLE = True
except ImportError:
    FITZ_AVAILABLE = False
    logger.warning("PyMuPDF (fitz) not installed – falling back to pdfplumber")

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False
    logger.warning("pdfplumber not installed")


# ── Regex patterns for common Indian financial document fields ─────────────────
_PATTERNS: Dict[str, str] = {
    "company_name":    r"(?:Company|Name of Company|Borrower)[:\s]+([A-Z][A-Za-z\s&\.]+(?:Pvt\.?\s*Ltd\.?|Limited|LLP|LLC)?)",
    "pan":             r"\b([A-Z]{5}[0-9]{4}[A-Z])\b",
    "gstin":           r"\b(\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z])\b",
    "cin":             r"\b([LU]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6})\b",
    "revenue":         r"(?:Revenue|Turnover|Net Sales)[^\d]*(\d[\d,\.]+)",
    "net_profit":      r"(?:Net Profit|PAT|Profit After Tax)[^\d]*(\d[\d,\.]+)",
    "total_assets":    r"(?:Total Assets)[^\d]*(\d[\d,\.]+)",
    "total_liabilities": r"(?:Total Liabilities)[^\d]*(\d[\d,\.]+)",
    "total_debt":      r"(?:Total Debt|Long.?term Borrowings)[^\d]*(\d[\d,\.]+)",
    "equity":          r"(?:Shareholder.?s? Equity|Net Worth)[^\d]*(\d[\d,\.]+)",
    "ebitda":          r"\bEBITDA\b[^\d]*(\d[\d,\.]+)",
    "interest_expense":r"(?:Finance Cost|Interest Expense)[^\d]*(\d[\d,\.]+)",
    "depreciation":    r"(?:Depreciation|D&A)[^\d]*(\d[\d,\.]+)",
}

_LEGAL_KEYWORDS = [
    "litigation", "arbitration", "case filed", "writ petition", "court order",
    "nclt", "nclat", "drt", "recovery", "fraud", "cheating", "default",
    "insolvency", "moratorium", "notice", "summons", "injunction",
]

_PROMOTER_TRIGGERS = [
    "managing director", "whole-time director", "promoter", "chairman",
    "director", "key managerial", "ceo", "cfo", "coo",
]


def _clean_number(raw: str) -> Optional[float]:
    """Convert Indian-format numbers (e.g. '1,23,45,678.90') to float."""
    cleaned = raw.replace(",", "").strip()
    try:
        return float(cleaned)
    except ValueError:
        return None


def _extract_with_fitz(path: str) -> str:
    """Extract full text from a PDF using PyMuPDF."""
    doc = fitz.open(path)
    pages = []
    for page in doc:
        pages.append(page.get_text("text"))
    doc.close()
    return "\n".join(pages)


def _extract_with_pdfplumber(path: str) -> str:
    """Extract full text from a PDF using pdfplumber."""
    with pdfplumber.open(path) as pdf:
        return "\n".join(p.extract_text() or "" for p in pdf.pages)


def _parse_fields(text: str) -> Dict[str, Any]:
    """Apply regex patterns to extract structured fields from raw text."""
    result: Dict[str, Any] = {}
    for field, pattern in _PATTERNS.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            raw = match.group(1).strip()
            if field in {"revenue", "net_profit", "total_assets", "total_liabilities",
                         "total_debt", "equity", "ebitda", "interest_expense", "depreciation"}:
                result[field] = _clean_number(raw)
            else:
                result[field] = raw
    return result


def _extract_legal_mentions(text: str) -> List[str]:
    """Return a list of legal keyword mentions found in text."""
    found = []
    lower = text.lower()
    for kw in _LEGAL_KEYWORDS:
        if kw in lower:
            found.append(kw)
    return list(set(found))


def _extract_promoters(text: str) -> List[str]:
    """Heuristically extract promoter/director names from text."""
    promoters = []
    lines = text.split("\n")
    for line in lines:
        lower_line = line.lower()
        if any(trigger in lower_line for trigger in _PROMOTER_TRIGGERS):
            # Try to grab the name: words with capital letters
            names = re.findall(r"\b[A-Z][a-z]+ [A-Z][a-z]+(?:\s[A-Z][a-z]+)?\b", line)
            promoters.extend(names)
    return list(set(promoters))[:10]  # Cap at 10


def parse_pdf(file_path: str) -> Dict[str, Any]:
    """
    Main entry point. Parse a PDF and return a structured dict.

    Returns a dict like:
    {
        "company_name": str | None,
        "pan": str | None,
        "gstin": str | None,
        "revenue": float | None,
        "net_profit": float | None,
        "total_assets": float | None,
        "total_liabilities": float | None,
        "total_debt": float | None,
        "equity": float | None,
        "ebitda": float | None,
        "interest_expense": float | None,
        "depreciation": float | None,
        "promoters": list[str],
        "legal_mentions": list[str],
        "legal_mention_count": int,
        "raw_text_preview": str,
        "pages_parsed": int,
        "source_file": str,
        "parse_method": str,
        "parse_success": bool,
    }
    """
    path = str(file_path)
    result: Dict[str, Any] = {
        "source_file": Path(path).name,
        "parse_success": False,
        "parse_method": "none",
    }

    raw_text = ""

    if FITZ_AVAILABLE:
        try:
            raw_text = _extract_with_fitz(path)
            result["parse_method"] = "pymupdf"
            result["parse_success"] = True
            # Count pages
            doc = fitz.open(path)
            result["pages_parsed"] = doc.page_count
            doc.close()
        except Exception as exc:
            logger.error("PyMuPDF failed: %s", exc)

    if not raw_text and PDFPLUMBER_AVAILABLE:
        try:
            raw_text = _extract_with_pdfplumber(path)
            result["parse_method"] = "pdfplumber"
            result["parse_success"] = True
        except Exception as exc:
            logger.error("pdfplumber failed: %s", exc)

    if not raw_text:
        logger.error("Could not extract text from %s", path)
        result["error"] = "No text extracted – ensure PDF is not image-only"
        result["promoters"] = []
        result["legal_mentions"] = []
        result["legal_mention_count"] = 0
        return result

    # Parse structured fields
    fields = _parse_fields(raw_text)
    result.update(fields)

    # Legal risk
    legal = _extract_legal_mentions(raw_text)
    result["legal_mentions"] = legal
    result["legal_mention_count"] = len(legal)

    # Promoters / directors
    result["promoters"] = _extract_promoters(raw_text)

    # Raw text preview (first 2000 chars for context)
    result["raw_text_preview"] = raw_text[:2000]

    if "pages_parsed" not in result:
        result["pages_parsed"] = raw_text.count("\x0c") + 1  # form-feed chars

    return result


def parse_text_document(text: str, source_name: str = "manual_input") -> Dict[str, Any]:
    """Parse a plain-text string (factory notes, interview notes, etc.)."""
    fields = _parse_fields(text)
    legal = _extract_legal_mentions(text)
    promoters = _extract_promoters(text)
    return {
        "source_file": source_name,
        "parse_method": "text_input",
        "parse_success": True,
        **fields,
        "legal_mentions": legal,
        "legal_mention_count": len(legal),
        "promoters": promoters,
        "raw_text_preview": text[:2000],
    }


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        result = parse_pdf(sys.argv[1])
        print(json.dumps(result, indent=2, default=str))
    else:
        print("Usage: python pdf_parser.py <path_to_pdf>")
