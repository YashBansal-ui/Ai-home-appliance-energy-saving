"""Forecast models.

To plug in YOUR model:
  1. Implement a class with fit(y_series) and predict(horizon) -> pd.Series
     (or adapt the wrapper below).
  2. Register it in MODELS.
The app only calls get_model(name) / fit / predict.
"""
from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression

from .features import build_supervised

MODEL_DIR = Path(__file__).resolve().parent / "models"
DAILY_MODEL_PATH = MODEL_DIR / "daily_household.pkl"
HOURLY_MODEL_PATH = MODEL_DIR / "hourly_household.pkl"


class _Base:
    name = "Base"

    def fit(self, y: pd.Series):
        raise NotImplementedError

    def predict(self, horizon: int) -> pd.Series:
        raise NotImplementedError

    def evaluation(self) -> dict | None:
        """Optional: return precomputed evaluation dict with actual/predicted/metrics."""
        return None


class SeasonalBaseline(_Base):
    """Weekday-aware mean baseline (no sklearn, always works)."""

    name = "Seasonal baseline"

    def fit(self, y: pd.Series):
        self.y = y.asfreq("D").fillna(0.0)
        self.global_mean = float(self.y.mean()) if len(self.y) else 0.0
        self.dow_mean = self.y.groupby(self.y.index.dayofweek).mean().to_dict()
        self.last = self.y.index.max()
        return self

    def predict(self, horizon: int) -> pd.Series:
        idx = pd.date_range(self.last + pd.Timedelta(days=1), periods=horizon, freq="D")
        vals = [float(self.dow_mean.get(d, self.global_mean)) for d in idx.dayofweek]
        return pd.Series(vals, index=idx, name="predicted")


class SklearnDailyRegressor(_Base):
    """Generic sklearn regressor on calendar+lag features over daily totals.

    Swap `model` with your own estimator (or load a pickle) and keep fit/predict.
    """

    def __init__(self, model=None, name="Sklearn model"):
        self.name = name
        self.model = model
        self._y = None
        self._last = None

    def fit(self, y: pd.Series):
        self._y = y.asfreq("D").fillna(0.0)
        self._last = self._y.index.max()
        X, yy = build_supervised(self._y)
        if len(X) < 20 or self.model is None:
            # fallback: keep mean
            self._fallback = float(self._y.mean()) if len(self._y) else 0.0
            self._fitted = False
            return self
        self.model.fit(X, yy)
        self._fitted = True
        return self

    def predict(self, horizon: int) -> pd.Series:
        if not getattr(self, "_fitted", False):
            idx = pd.date_range(self._last + pd.Timedelta(days=1), periods=horizon, freq="D")
            return pd.Series([getattr(self, "_fallback", 0.0)] * horizon, index=idx, name="predicted")
        hist = self._y.copy()
        preds = []
        for _ in range(horizon):
            next_day = hist.index.max() + pd.Timedelta(days=1)
            # build one-row features from history
            row = {}
            row["hour"] = 0
            row["dayofweek"] = next_day.dayofweek
            row["month"] = next_day.month
            row["day"] = next_day.day
            row["is_weekend"] = int(next_day.dayofweek >= 5)
            for l in (1, 2, 3, 7, 14):
                row[f"lag_{l}"] = float(hist.iloc[-l]) if len(hist) >= l else float(hist.mean())
            for w in (3, 7, 14):
                tail = hist.iloc[-w:] if len(hist) >= w else hist
                row[f"roll_mean_{w}"] = float(tail.mean())
                row[f"roll_std_{w}"] = float(tail.std()) if len(tail) > 1 else 0.0
            Xn = pd.DataFrame([row])
            # align to training columns if model stored them
            if hasattr(self.model, "feature_names_in_"):
                for c in self.model.feature_names_in_:
                    if c not in Xn.columns:
                        Xn[c] = 0.0
                Xn = Xn[list(self.model.feature_names_in_)]
            pred = float(self.model.predict(Xn)[0])
            pred = max(pred, 0.0)
            preds.append(pred)
            hist.loc[next_day] = pred
        idx = pd.date_range(self._last + pd.Timedelta(days=1), periods=horizon, freq="D")
        return pd.Series(preds, index=idx, name="predicted")


def make_random_forest():
    return SklearnDailyRegressor(
        RandomForestRegressor(n_estimators=200, random_state=42, min_samples_leaf=2, n_jobs=-1),
        name="Sklearn Random Forest",
    )


def make_gradient_boosting():
    return SklearnDailyRegressor(
        GradientBoostingRegressor(random_state=42),
        name="Sklearn Gradient Boosting",
    )


def make_linear():
    return SklearnDailyRegressor(LinearRegression(), name="Sklearn Linear Regression")


class PretrainedDailyEnsemble(_Base):
    """Loads the project's trained daily ensemble model output (LR 70% + GB 30%).

    This uses the same prediction model produced by the ML training pipeline
    (Daily_prediction/output.pkl). It exposes precomputed holdout metrics and
    the next-7-days forecast from that model.
    """

    name = "Daily Ensemble (project model)"

    def __init__(self, path: Path = DAILY_MODEL_PATH):
        self.path = Path(path)
        self._payload = None
        self._y = None
        self._last = None

    def _load(self):
        if self._payload is None:
            if not self.path.exists():
                raise FileNotFoundError(f"Model output not found: {self.path}")
            self._payload = joblib.load(self.path)
        return self._payload

    def fit(self, y: pd.Series):
        self._y = y.asfreq("D").fillna(0.0)
        self._last = self._y.index.max()
        # ensure payload is readable; if missing, we'll fall back in predict/evaluation
        try:
            self._load()
        except Exception:
            self._payload = None
        return self

    def evaluation(self) -> dict | None:
        try:
            payload = self._load()
        except Exception:
            return None
        test = payload.get("test_predictions")
        metrics = payload.get("metrics", {}).get("Ensemble", {})
        if test is None or "Actual" not in test or "Ensemble" not in test:
            return None
        actual = pd.Series(test["Actual"], name="actual")
        predicted = pd.Series(test["Ensemble"], name="predicted")
        actual.index = pd.to_datetime(actual.index)
        predicted.index = pd.to_datetime(predicted.index)
        return {
            "mae": float(metrics.get("MAE", np.nan)),
            "rmse": float(metrics.get("RMSE", np.nan)),
            "r2": float(metrics.get("R2", np.nan)),
            "actual": actual,
            "predicted": predicted,
            "source": "precomputed holdout (project model)",
        }

    def predict(self, horizon: int) -> pd.Series:
        horizon = max(int(horizon), 1)
        try:
            payload = self._load()
            future = payload.get("future_predictions")
            if future is not None and "Ensemble" in future:
                pred = pd.Series(future["Ensemble"], name="predicted")
                pred.index = pd.to_datetime(pred.index)
                pred = pred.sort_index()
                # If the requested horizon matches/within available precomputed range, use it.
                if len(pred) >= horizon:
                    return pred.iloc[:horizon]
                # Extend beyond precomputed horizon using a simple seasonal baseline anchored to history.
                if self._y is not None and len(self._y):
                    base = SeasonalBaseline().fit(self._y)
                    # anchor baseline to last available prediction day
                    base.last = pred.index.max()
                    extra = base.predict(horizon - len(pred))
                    out = pd.concat([pred, extra])
                    out.name = "predicted"
                    return out.iloc[:horizon]
                return pred.iloc[:horizon]
        except Exception:
            pass
        # Fallback: seasonal baseline on provided history
        if self._y is None or len(self._y) == 0:
            idx = pd.date_range(pd.Timestamp.today().normalize() + pd.Timedelta(days=1), periods=horizon, freq="D")
            return pd.Series([0.0] * horizon, index=idx, name="predicted")
        return SeasonalBaseline().fit(self._y).predict(horizon)


# ---- YOUR MODEL HOOK -------------------------------------------------
# Replace this class (or load your pickle) and add it to MODELS.
class MyModel(_Base):
    name = "My Model (plug-in)"

    def fit(self, y: pd.Series):
        # TODO: load/train your model here. Example:
        #   import joblib; self.model = joblib.load('ml/my_model.pkl')
        self._baseline = SeasonalBaseline().fit(y)
        return self

    def predict(self, horizon: int) -> pd.Series:
        # TODO: return pd.Series of kWh predictions indexed by future dates.
        return self._baseline.predict(horizon)
# ----------------------------------------------------------------------


MODELS = {
    "Daily Ensemble (project model)": PretrainedDailyEnsemble,
    "Seasonal baseline": SeasonalBaseline,
    "Sklearn Random Forest": make_random_forest,
    "Sklearn Gradient Boosting": make_gradient_boosting,
    "Sklearn Linear Regression": make_linear,
    "My Model (plug-in)": MyModel,
}


def get_model(name: str):
    factory = MODELS.get(name) or PretrainedDailyEnsemble
    return factory()
