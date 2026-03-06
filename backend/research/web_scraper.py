"""
web_scraper.py – Web research module for corporate intelligence gathering.

Uses DuckDuckGo Search (no API key required) + BeautifulSoup for scraping.
Falls back gracefully if network is unavailable.
"""
from __future__ import annotations

import logging
import time
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

try:
    from duckduckgo_search import DDGS
    DDGS_AVAILABLE = True
except ImportError:
    DDGS_AVAILABLE = False
    logger.warning("duckduckgo-search not installed")

try:
    import requests
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False
    logger.warning("requests / beautifulsoup4 not installed")

import config

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/123.0.0.0 Safari/537.36"
    )
}


# ── DuckDuckGo Search ─────────────────────────────────────────────────────────

def ddg_search(
    query: str,
    max_results: int = None,
    region: str = "in-en",   # India-English results
) -> List[Dict[str, str]]:
    """
    Perform a DuckDuckGo search and return structured results.

    Returns:
        [{"title": ..., "href": ..., "body": ...}, ...]
    """
    if not config.WEB_SEARCH_ENABLED:
        return []

    if not DDGS_AVAILABLE:
        logger.error("duckduckgo-search not installed")
        return []

    n = max_results or config.WEB_SEARCH_MAX_RESULTS
    results = []
    try:
        with DDGS() as ddgs:
            for r in ddgs.text(query, region=region, max_results=n):
                results.append({
                    "title": r.get("title", ""),
                    "href": r.get("href", ""),
                    "body": r.get("body", ""),
                })
    except Exception as exc:
        logger.warning("DuckDuckGo search failed for '%s': %s", query, exc)

    return results


def search_company_news(company_name: str, max_results: int = 5) -> List[Dict]:
    """Search for recent news about a company."""
    queries = [
        f'"{company_name}" fraud OR litigation OR default India',
        f'"{company_name}" financial results 2024 India',
        f'"{company_name}" RBI NPA OR NCLT',
    ]
    all_results = []
    for q in queries:
        results = ddg_search(q, max_results=max_results // len(queries) + 1)
        for r in results:
            r["query"] = q
            r["category"] = "news"
        all_results.extend(results)
    return all_results[:max_results]


def search_sector_news(sector: str, max_results: int = 5) -> List[Dict]:
    """Search for sector-level macro news."""
    query = f"{sector} industry India outlook 2024 2025 credit risk"
    results = ddg_search(query, max_results=max_results)
    for r in results:
        r["category"] = "sector"
    return results


def search_promoter_background(
    promoter_names: List[str],
    company_name: str = "",
) -> List[Dict]:
    """Search for promoter background, fraud cases, credit history."""
    results = []
    for name in promoter_names[:3]:  # Limit to top 3 promoters
        query = f'"{name}" {company_name} fraud OR NCLT OR defaulter OR guarantee India'
        hits = ddg_search(query, max_results=3)
        for h in hits:
            h["promoter"] = name
            h["category"] = "governance"
        results.extend(hits)
    return results


def search_legal_cases(
    company_name: str,
    pan: str = "",
    gstin: str = "",
) -> List[Dict]:
    """Search for legal cases, DRT hearings, NCLT proceedings."""
    queries = [
        f'"{company_name}" NCLT OR DRT OR NPA OR default',
        f'"{company_name}" court case OR litigation India',
    ]
    if pan:
        queries.append(f"{pan} RBI defaulter OR fraud")
    results = []
    for q in queries:
        hits = ddg_search(q, max_results=3)
        for h in hits:
            h["category"] = "legal"
            h["query"] = q
        results.extend(hits)
    return results


# ── Content Scraper ───────────────────────────────────────────────────────────

def scrape_url(url: str, timeout: int = None) -> Dict[str, Any]:
    """
    Scrape text content from a URL.

    Returns:
        {"url": ..., "title": ..., "text": ..., "status": "ok"|"error"}
    """
    if not BS4_AVAILABLE:
        return {"url": url, "status": "error", "error": "requests/bs4 not installed"}

    t = timeout or config.WEB_SEARCH_TIMEOUT
    try:
        resp = requests.get(url, headers=_HEADERS, timeout=t)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")

        # Remove script / style tags
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()

        title = soup.title.string if soup.title else ""
        # Extract meaningful paragraphs
        paragraphs = [p.get_text(strip=True) for p in soup.find_all("p") if len(p.get_text(strip=True)) > 50]
        text = " ".join(paragraphs)[:5000]  # Cap at 5000 chars

        return {
            "url": url,
            "domain": urlparse(url).netloc,
            "title": title.strip() if title else "",
            "text": text,
            "status": "ok",
        }
    except requests.exceptions.Timeout:
        return {"url": url, "status": "error", "error": "Request timed out"}
    except requests.exceptions.HTTPError as exc:
        return {"url": url, "status": "error", "error": f"HTTP {exc.response.status_code}"}
    except Exception as exc:
        logger.warning("Scrape failed for %s: %s", url, exc)
        return {"url": url, "status": "error", "error": str(exc)}


def research_company(
    company_name: str,
    promoters: List[str] = None,
    pan: str = "",
    gstin: str = "",
    scrape_content: bool = False,
) -> Dict[str, Any]:
    """
    Comprehensive web research on a company.
    Aggregates news, legal, promoter, and sector intelligence.
    """
    if not config.WEB_SEARCH_ENABLED:
        return {"status": "disabled", "message": "Web search disabled in config"}

    research: Dict[str, Any] = {
        "company_name": company_name,
        "status": "ok",
        "news": [],
        "legal": [],
        "governance": [],
    }

    # News
    research["news"] = search_company_news(company_name, max_results=5)

    # Legal
    research["legal"] = search_legal_cases(company_name, pan, gstin)

    # Governance
    if promoters:
        research["governance"] = search_promoter_background(promoters, company_name)

    # Optional: scrape top result content
    if scrape_content and research["news"]:
        top_url = research["news"][0].get("href", "")
        if top_url:
            research["top_article"] = scrape_url(top_url)

    research["total_results"] = (
        len(research["news"]) + len(research["legal"]) + len(research["governance"])
    )

    return research
