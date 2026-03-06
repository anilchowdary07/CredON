"""
table_extractor.py – Extract structured tables from PDFs and CSV files.

Uses pdfplumber for PDF tables and pandas for CSV ingestion.
Returns normalized DataFrames and JSON-serialisable dicts.
"""
from __future__ import annotations

import io
import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

logger = logging.getLogger(__name__)

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False
    logger.warning("pdfplumber not installed – PDF table extraction disabled")


# ── Known financial table headers ─────────────────────────────────────────────
_FINANCIAL_HEADERS = {
    "balance_sheet": ["assets", "liabilities", "equity", "net worth", "borrowings"],
    "profit_loss":   ["revenue", "sales", "expenses", "profit", "ebitda", "pat", "taxes"],
    "cash_flow":     ["cash", "operating activities", "investing", "financing"],
    "ratios":        ["ratio", "current ratio", "de ratio", "roe", "roce"],
}


def _clean_cell(value: Any) -> Any:
    """Clean individual cell value – strip whitespace and convert numbers."""
    if value is None:
        return None
    val = str(value).strip()
    # Remove Indian comma-formatting and currency symbols
    val_clean = re.sub(r"[₹,\s]", "", val)
    try:
        return float(val_clean)
    except ValueError:
        return val


def _clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Normalise a raw table DataFrame."""
    # Drop fully null rows/columns
    df = df.dropna(how="all").reset_index(drop=True)
    # Use first non-null row as header if unnamed
    if all(str(c).startswith("Unnamed") for c in df.columns):
        df.columns = df.iloc[0]
        df = df[1:].reset_index(drop=True)
    # Clean all cells
    df = df.applymap(_clean_cell)
    return df


def _classify_table(df: pd.DataFrame) -> str:
    """Heuristically classify a table type from column names."""
    col_text = " ".join(str(c).lower() for c in df.columns)
    for table_type, keywords in _FINANCIAL_HEADERS.items():
        if any(kw in col_text for kw in keywords):
            return table_type
    return "unknown"


# ── PDF Table Extraction ───────────────────────────────────────────────────────

def extract_tables_from_pdf(pdf_path: str) -> List[Dict]:
    """
    Extract all tables from a PDF using pdfplumber.

    Returns a list of dicts:
    [
        {
            "page": int,
            "table_index": int,
            "table_type": str,       # classified type
            "columns": list,
            "rows": int,
            "data": list[dict],      # JSON-serialisable records
            "dataframe": pd.DataFrame,
        },
        ...
    ]
    """
    if not PDFPLUMBER_AVAILABLE:
        logger.error("pdfplumber not installed.")
        return []

    results = []
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):
            tables = page.extract_tables()
            for t_idx, raw_table in enumerate(tables):
                if not raw_table or len(raw_table) < 2:
                    continue
                try:
                    df = pd.DataFrame(raw_table[1:], columns=raw_table[0])
                    df = _clean_dataframe(df)
                    if df.empty:
                        continue
                    table_type = _classify_table(df)
                    results.append({
                        "page": page_num,
                        "table_index": t_idx,
                        "table_type": table_type,
                        "columns": list(df.columns),
                        "rows": len(df),
                        "data": df.to_dict(orient="records"),
                        "dataframe": df,
                    })
                except Exception as exc:
                    logger.warning("Table parsing error on page %d: %s", page_num, exc)
    return results


# ── CSV Ingestion ──────────────────────────────────────────────────────────────

def ingest_gst_csv(csv_path: str) -> Dict[str, Any]:
    """
    Ingest a GST filing CSV file. Expected columns:
    period, gstin, taxable_turnover, tax_paid, returns_filed

    Returns aggregated summary + raw DataFrame.
    """
    try:
        df = pd.read_csv(csv_path)
    except Exception as exc:
        return {"error": str(exc), "status": "failed"}

    # Normalise column names
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    summary: Dict[str, Any] = {"source": str(Path(csv_path).name), "status": "ok"}

    # Try to detect turnover column
    turnover_col = next(
        (c for c in df.columns if "turnover" in c or "sales" in c or "revenue" in c), None
    )
    if turnover_col:
        df[turnover_col] = pd.to_numeric(df[turnover_col], errors="coerce")
        summary["gst_total_turnover"] = float(df[turnover_col].sum())
        summary["gst_avg_monthly_turnover"] = float(df[turnover_col].mean())
        summary["gst_periods"] = int(df[turnover_col].count())

    tax_col = next((c for c in df.columns if "tax" in c and "paid" in c), None)
    if tax_col:
        df[tax_col] = pd.to_numeric(df[tax_col], errors="coerce")
        summary["gst_total_tax_paid"] = float(df[tax_col].sum())

    summary["raw_columns"] = list(df.columns)
    summary["row_count"] = len(df)
    summary["dataframe"] = df

    return summary


def ingest_bank_statement_csv(csv_path: str) -> Dict[str, Any]:
    """
    Ingest a bank statement CSV file. Expected columns:
    date, description, credit, debit, balance

    Returns aggregated summary + cleaned DataFrame.
    """
    try:
        df = pd.read_csv(csv_path)
    except Exception as exc:
        return {"error": str(exc), "status": "failed"}

    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    summary: Dict[str, Any] = {"source": str(Path(csv_path).name), "status": "ok"}

    credit_col = next((c for c in df.columns if "credit" in c or "deposit" in c), None)
    debit_col = next((c for c in df.columns if "debit" in c or "withdrawal" in c), None)
    balance_col = next((c for c in df.columns if "balance" in c), None)
    date_col = next((c for c in df.columns if "date" in c), None)

    if credit_col:
        df[credit_col] = pd.to_numeric(df[credit_col], errors="coerce").fillna(0)
        summary["total_credits"] = float(df[credit_col].sum())
        summary["avg_monthly_credit"] = float(df[credit_col].mean())
        summary["credit_transactions"] = int((df[credit_col] > 0).sum())

    if debit_col:
        df[debit_col] = pd.to_numeric(df[debit_col], errors="coerce").fillna(0)
        summary["total_debits"] = float(df[debit_col].sum())

    if balance_col:
        df[balance_col] = pd.to_numeric(df[balance_col], errors="coerce")
        summary["avg_balance"] = float(df[balance_col].mean())
        summary["min_balance"] = float(df[balance_col].min())
        summary["max_balance"] = float(df[balance_col].max())
        summary["balance_volatility"] = float(df[balance_col].std())

    if date_col:
        df[date_col] = pd.to_datetime(df[date_col], errors="coerce", dayfirst=True)
        summary["statement_start"] = str(df[date_col].min())
        summary["statement_end"] = str(df[date_col].max())

    summary["raw_columns"] = list(df.columns)
    summary["row_count"] = len(df)
    summary["dataframe"] = df

    return summary


def ingest_transaction_csv(csv_path: str) -> Dict[str, Any]:
    """
    Ingest a transaction network CSV for circular trading detection.
    Expected columns: from_entity, to_entity, amount, date
    """
    try:
        df = pd.read_csv(csv_path)
    except Exception as exc:
        return {"error": str(exc), "status": "failed"}

    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    # Require from/to columns
    from_col = next((c for c in df.columns if "from" in c or "sender" in c), None)
    to_col = next((c for c in df.columns if "to" in c or "receiver" in c or "recipient" in c), None)
    amount_col = next((c for c in df.columns if "amount" in c or "value" in c), None)

    summary: Dict[str, Any] = {
        "source": str(Path(csv_path).name),
        "status": "ok",
        "from_col": from_col,
        "to_col": to_col,
        "amount_col": amount_col,
        "row_count": len(df),
        "dataframe": df,
    }

    if amount_col:
        df[amount_col] = pd.to_numeric(df[amount_col], errors="coerce")
        summary["total_volume"] = float(df[amount_col].sum())

    if from_col and to_col:
        summary["unique_entities"] = int(
            pd.concat([df[from_col], df[to_col]]).nunique()
        )

    return summary
