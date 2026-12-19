"""Feature engineering for forecasting/anomaly models."""
from __future__ import annotations
import pandas as pd
import numpy as np


def make_time_features(index: pd.DatetimeIndex) -> pd.DataFrame:
    return pd.DataFrame({
        "hour": index.hour,
        "dayofweek": index.dayofweek,
        "month": index.month,
        "day": index.day,
        "is_weekend": (index.dayofweek >= 5).astype(int),
    }, index=index)


def make_lag_features(y: pd.Series, lags=(1, 2, 3, 7, 14), rolling=(3, 7, 14)) -> pd.DataFrame:
    df = pd.DataFrame(index=y.index)
    for l in lags:
        df[f"lag_{l}"] = y.shift(l)
    for w in rolling:
        df[f"roll_mean_{w}"] = y.shift(1).rolling(w).mean()
        df[f"roll_std_{w}"] = y.shift(1).rolling(w).std().fillna(0)
    return df


def build_supervised(daily: pd.Series) -> tuple[pd.DataFrame, pd.Series]:
    """Daily total kWh series -> (X, y) with calendar + lag/rolling features."""
    daily = daily.asfreq("D").fillna(0.0)
    X = pd.concat([make_time_features(daily.index), make_lag_features(daily)], axis=1)
    y = daily.rename("y")
    data = pd.concat([X, y], axis=1).dropna()
    return data.drop(columns=["y"]), data["y"]
