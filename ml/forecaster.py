"""Forecast models.

To plug in YOUR model:
  1. Implement a class with fit(y_series) and predict(horizon) -> pd.Series
     (or adapt the wrapper below).
  2. Register it in MODELS.
The app only calls get_model(name) / fit / predict.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from .features import build_supervised, make_time_features, make_lag_features


class _Base:
    name = "Base"
    def fit(self, y: pd.Series):
        raise NotImplementedError
    def predict(self, horizon: int) -> pd.Series:
        raise NotImplementedError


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
        for i in range(horizon):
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
    "Seasonal baseline": SeasonalBaseline,
    "Sklearn Random Forest": make_random_forest,
    "Sklearn Gradient Boosting": make_gradient_boosting,
    "Sklearn Linear Regression": make_linear,
    "My Model (plug-in)": MyModel,
}


def get_model(name: str):
    factory = MODELS.get(name) or make_random_forest
    return factory()
