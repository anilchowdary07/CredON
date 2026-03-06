"""
credit_scoring_model.py – LightGBM-based Credit Scoring Model

Trains on synthetic data if no labelled dataset is available.
Provides probability of default (PD) estimate alongside the score.
Falls back gracefully to rule-based scoring on CPU-only machines.
"""
from __future__ import annotations

import logging
import os
import json
import numpy as np
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

# ── Optional heavy imports ────────────────────────────────────────────────────
try:
    import lightgbm as lgb
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import roc_auc_score
    from sklearn.preprocessing import StandardScaler
    LGBM_AVAILABLE = True
except ImportError:
    LGBM_AVAILABLE = False
    logger.warning("LightGBM / scikit-learn not installed; falling back to rule-based scoring.")


FEATURE_NAMES = [
    "composite_score",
    "financial_health_score",
    "cash_flow_score",
    "fraud_score",
    "governance_score",
    "legal_score",
    "sector_score",
    "operational_score",
    "current_ratio",
    "debt_to_equity",
    "interest_coverage",
    "net_profit_margin",
    "dscr",
    "ccc_days",
    "gst_bank_mismatch_pct",
]


class CreditScoringModel:
    """Thin LightGBM wrapper with synthetic-data training fallback."""

    def __init__(self, model_path: Optional[str] = None):
        self.model = None
        self.scaler = StandardScaler() if LGBM_AVAILABLE else None
        self.is_trained = False
        self.model_path = model_path or "./database/credit_model.lgb"

        if model_path and os.path.exists(model_path) and LGBM_AVAILABLE:
            self._load(model_path)

    # ── Public API ─────────────────────────────────────────────────────────────

    def predict(self, features: Dict[str, float]) -> Dict[str, Any]:
        """
        Return probability of default (PD) and credit score.

        Parameters
        ----------
        features : dict of feature_name → float value

        Returns
        -------
        {"pd": float, "credit_score": int, "grade": str, "method": str}
        """
        if self.is_trained and LGBM_AVAILABLE:
            return self._lgbm_predict(features)
        return self._rule_based_predict(features)

    def train_on_synthetic(self, n_samples: int = 2000, seed: int = 42) -> Dict[str, float]:
        """Train LightGBM on synthetic data and return evaluation metrics."""
        if not LGBM_AVAILABLE:
            logger.warning("LightGBM not available; training skipped.")
            return {}
        np.random.seed(seed)
        X, y = _generate_synthetic_dataset(n_samples, seed)
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=seed)
        self.scaler.fit(X_train)
        X_train_s = self.scaler.transform(X_train)
        X_test_s = self.scaler.transform(X_test)

        dtrain = lgb.Dataset(X_train_s, label=y_train)
        dval = lgb.Dataset(X_test_s, label=y_test, reference=dtrain)
        params = {
            "objective": "binary",
            "metric": "auc",
            "learning_rate": 0.05,
            "num_leaves": 31,
            "min_data_in_leaf": 20,
            "verbose": -1,
            "n_jobs": -1,
        }
        self.model = lgb.train(
            params,
            dtrain,
            num_boost_round=300,
            valid_sets=[dval],
            callbacks=[lgb.early_stopping(30), lgb.log_evaluation(0)],
        )
        y_pred = self.model.predict(X_test_s)
        auc = roc_auc_score(y_test, y_pred)
        self.is_trained = True
        self._save()
        return {"auc": round(auc, 4), "n_train": len(X_train), "n_test": len(X_test)}

    # ── Internal ───────────────────────────────────────────────────────────────

    def _lgbm_predict(self, features: Dict[str, float]) -> Dict[str, Any]:
        x = np.array([features.get(f, 0.0) for f in FEATURE_NAMES]).reshape(1, -1)
        x_s = self.scaler.transform(x)
        pd_val = float(self.model.predict(x_s)[0])
        credit_score = _pd_to_score(pd_val)
        return {
            "pd": round(pd_val, 4),
            "credit_score": credit_score,
            "grade": _score_to_grade(credit_score),
            "method": "lightgbm",
        }

    def _rule_based_predict(self, features: Dict[str, float]) -> Dict[str, Any]:
        composite = features.get("composite_score", 60.0)
        fraud = features.get("fraud_score", 10.0)
        # Simple heuristic PD
        pd_val = max(0.005, min(0.95, (100 - composite + fraud * 0.5) / 150))
        credit_score = _pd_to_score(pd_val)
        return {
            "pd": round(pd_val, 4),
            "credit_score": credit_score,
            "grade": _score_to_grade(credit_score),
            "method": "rule_based",
        }

    def _save(self):
        if not self.is_trained:
            return
        os.makedirs(os.path.dirname(self.model_path) or ".", exist_ok=True)
        self.model.save_model(self.model_path)

    def _load(self, path: str):
        try:
            self.model = lgb.Booster(model_file=path)
            self.is_trained = True
            logger.info("Loaded credit model from %s", path)
        except Exception as e:
            logger.warning("Could not load model: %s", e)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _pd_to_score(pd: float) -> int:
    """Convert probability of default to 300-850 credit score."""
    score = int(850 - (pd ** 0.5) * 550)
    return max(300, min(850, score))


def _score_to_grade(score: int) -> str:
    if score >= 800:
        return "AAA"
    if score >= 760:
        return "AA"
    if score >= 720:
        return "A"
    if score >= 680:
        return "BBB"
    if score >= 620:
        return "BB"
    if score >= 560:
        return "B"
    return "C"


def _generate_synthetic_dataset(n: int, seed: int) -> Tuple[np.ndarray, np.ndarray]:
    """
    Generate plausible synthetic credit data for training.
    Labels: 1 = default, 0 = performing.
    """
    rng = np.random.default_rng(seed)
    X = rng.uniform(0, 100, size=(n, len(FEATURE_NAMES)))

    # Composite score and PD are strongly correlated
    composite = X[:, 0]
    fraud = X[:, 3]
    dscr_raw = rng.uniform(0.5, 3.0, size=n)
    X[:, 12] = dscr_raw

    pd_base = (100 - composite) / 100 * 0.5 + fraud / 100 * 0.3 + (1.5 - np.clip(dscr_raw, 0.5, 3.0)) / 5
    pd_base = np.clip(pd_base, 0.01, 0.99)
    y = rng.binomial(1, pd_base).astype(int)
    return X, y
