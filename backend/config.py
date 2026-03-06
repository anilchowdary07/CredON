"""
Intelli-Credit Configuration Settings
All environment variables can be overridden via a .env file.
"""
import os
from pathlib import Path
from typing import Dict

# ── Directory Roots ────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).parent

# ── LLM Configuration (Ollama – optional, no GPU required by default) ──────────
OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
LLM_MODEL: str = os.getenv("LLM_MODEL", "llama3")          # or "mistral"
LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.1"))
LLM_MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", "2048"))
# Set LLM_ENABLED=true in .env when you have Ollama running (GPU laptop)
LLM_ENABLED: bool = os.getenv("LLM_ENABLED", "false").lower() == "true"

# ── Embedding Model (sentence-transformers, CPU-safe) ──────────────────────────
EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
EMBEDDINGS_ENABLED: bool = os.getenv("EMBEDDINGS_ENABLED", "false").lower() == "true"

# ── Storage Paths ─────────────────────────────────────────────────────────────
VECTOR_DB_PATH: str = os.getenv("VECTOR_DB_PATH", str(BASE_DIR / "database" / "faiss_index"))
METADATA_DB_PATH: str = os.getenv("METADATA_DB_PATH", str(BASE_DIR / "database" / "metadata.db"))
UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", str(BASE_DIR / "uploads"))
OUTPUT_DIR: str = os.getenv("OUTPUT_DIR", str(BASE_DIR / "outputs"))
SAMPLE_DATA_DIR: str = str(BASE_DIR / "sample_data")

# Create directories on import
for _d in [UPLOAD_DIR, OUTPUT_DIR, str(BASE_DIR / "database")]:
    os.makedirs(_d, exist_ok=True)

# ── Credit Committee Agent Weights ────────────────────────────────────────────
# Must sum to 1.0
AGENT_WEIGHTS: Dict[str, float] = {
    "financial_health": 0.30,
    "cash_flow":        0.20,
    "fraud":            0.20,   # Inverted: high fraud score → lower composite
    "governance":       0.10,
    "legal":            0.10,
    "sector":           0.05,
    "operational":      0.05,
}

# ── Risk Thresholds ───────────────────────────────────────────────────────────
RISK_THRESHOLDS: Dict[str, float] = {
    "approve_min_score":      65.0,   # Minimum composite score to APPROVE (0-100)
    "approve_max_fraud":      30.0,   # Reject if fraud score exceeds this
    "dscr_min":                1.25,  # Minimum Debt Service Coverage Ratio
    "de_ratio_max":            3.0,   # Maximum Debt-to-Equity ratio
    "interest_coverage_min":   1.5,   # Minimum Interest Coverage Ratio
    "gst_bank_mismatch_max":  20.0,  # Maximum allowed GST/bank turnover mismatch %
    "current_ratio_min":       1.0,   # Minimum current ratio
}

# ── Indian Sector Benchmarks ──────────────────────────────────────────────────
SECTOR_BENCHMARKS: Dict[str, Dict] = {
    "steel":           {"avg_margin": 8.5,  "avg_de": 1.2, "default_rate": 3.2, "growth": 5.0},
    "textile":         {"avg_margin": 6.0,  "avg_de": 1.5, "default_rate": 4.1, "growth": 4.0},
    "pharma":          {"avg_margin": 15.0, "avg_de": 0.8, "default_rate": 1.5, "growth": 9.0},
    "real_estate":     {"avg_margin": 12.0, "avg_de": 2.5, "default_rate": 6.8, "growth": 7.0},
    "it":              {"avg_margin": 20.0, "avg_de": 0.3, "default_rate": 0.8, "growth": 12.0},
    "fmcg":            {"avg_margin": 10.0, "avg_de": 0.7, "default_rate": 1.2, "growth": 6.0},
    "infrastructure":  {"avg_margin": 9.0,  "avg_de": 2.8, "default_rate": 5.5, "growth": 8.0},
    "auto":            {"avg_margin": 7.0,  "avg_de": 1.0, "default_rate": 2.5, "growth": 5.5},
    "chemicals":       {"avg_margin": 10.5, "avg_de": 0.9, "default_rate": 2.0, "growth": 7.5},
    "default":         {"avg_margin": 8.0,  "avg_de": 1.5, "default_rate": 3.5, "growth": 6.0},
}

# ── API Settings ──────────────────────────────────────────────────────────────
API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
API_PORT: int = int(os.getenv("API_PORT", "8000"))
CORS_ORIGINS: list = os.getenv(
    "CORS_ORIGINS", "http://localhost:3000,http://localhost:3001"
).split(",")

# ── Loan Product Parameters (Indian Banking Context) ──────────────────────────
LOAN_PARAMS: Dict = {
    "base_rate":          10.5,      # Base lending rate (%)
    "risk_premium_max":    5.0,      # Max risk premium added to base rate
    "min_loan_amount":  1_000_000,   # ₹10 Lakhs
    "max_loan_amount": 10_000_000_000,  # ₹1000 Crores
    "tenure_months":   [12, 24, 36, 48, 60, 84, 120],
}

# ── Web Research Settings ─────────────────────────────────────────────────────
WEB_SEARCH_MAX_RESULTS: int = int(os.getenv("WEB_SEARCH_MAX_RESULTS", "5"))
WEB_SEARCH_TIMEOUT: int = int(os.getenv("WEB_SEARCH_TIMEOUT", "10"))
WEB_SEARCH_ENABLED: bool = os.getenv("WEB_SEARCH_ENABLED", "true").lower() == "true"

# ── Benford Analysis ──────────────────────────────────────────────────────────
BENFORD_EXPECTED = {
    1: 30.1, 2: 17.6, 3: 12.5, 4: 9.7, 5: 7.9,
    6: 6.7,  7: 5.8,  8: 5.1,  9: 4.6,
}
