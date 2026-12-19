"""Glue between pages and data/ml/analysis layers.

Pages should call these functions instead of touching ml/ or analysis/ directly,
so swapping models or data only happens here / in ml/.
"""
from __future__ import annotations
import pandas as pd
import streamlit as st

from .data_loader import load_default, load_source
from .state import get_settings, init_state
from analysis import metrics
from ml.forecaster import get_model, MODELS
from ml.evaluate import evaluate_holdout
from ml.anomaly import detect as detect_anomalies, DETECTORS
from ml.recommender import recommend as recommend_rules


@st.cache_data(show_spinner=False)
def _load_default_cached():
    return load_default()


def get_data() -> tuple[pd.DataFrame, dict]:
    """Return (df, report). Uses uploaded df from session if present, else bundled default."""
    init_state()
    up = st.session_state.get("uploaded_df")
    if up is not None:
        return up, {"source": st.session_state.get("data_source", "Uploaded file"), "rows_out": len(up),
                    "start": str(up.index.min()), "end": str(up.index.max()), "notes": ["Using uploaded dataset from session."]}
    return _load_default_cached()


def get_date_bounds(df: pd.DataFrame):
    if df is None or df.empty:
        today = pd.Timestamp.today().normalize()
        return today - pd.Timedelta(days=30), today
    return df.index.min().normalize(), df.index.max().normalize()


def kpis(df, start, end):
    s = get_settings()
    return metrics.kpis(df, start, end, float(s["tariff"]))


def period_change(cur, prev):
    return metrics.pct_change(cur, prev)


def daily_totals(df, start, end):
    return metrics.daily_totals(df, start, end)


def weekly_totals(df, start, end):
    return metrics.weekly_totals(df, start, end)


def monthly_totals(df, start, end):
    return metrics.monthly_totals(df, start, end)


def appliance_table(df, start, end):
    s = get_settings()
    return metrics.appliance_table(df, start, end, float(s["tariff"]))


def hourly_heatmap(df, start, end):
    return metrics.hourly_heatmap(df, start, end)


def forecast(df: pd.DataFrame, horizon_days: int | None = None, model_name: str | None = None):
    """Return dict with forecast series + evaluation on daily totals."""
    s = get_settings()
    horizon = int(horizon_days or s.get("forecast_horizon_days", 7))
    name = model_name or s.get("forecast_model", "Sklearn Random Forest")
    daily = df["Total"].resample("D").sum().asfreq("D").fillna(0.0)
    # evaluate (holdout)
    # Keep the default model choice consistent with the app; the model is fully pluggable.
    eval_result = evaluate_holdout(daily, lambda: get_model(name), test_days=min(14, max(7, len(daily)//5)))
    # fit on full data for future forecast
    model = get_model(name)
    model.fit(daily)
    future = model.predict(horizon)
    return {
        "model": name,
        "horizon": horizon,
        "daily": daily,
        "future": future,
        "eval": eval_result,
    }


def anomalies(df: pd.DataFrame, start, end):
    s = get_settings()
    name = s.get("anomaly_model", "Sklearn Isolation Forest")
    return detect_anomalies(
        name, df, start, end,
        moderate_pct=float(s.get("anomaly_moderate_pct", 30)),
        high_pct=float(s.get("anomaly_high_pct", 100)),
        window_days=int(s.get("anomaly_window_days", 14)),
    )


def recommendations(df: pd.DataFrame, start, end):
    s = get_settings()
    return recommend_rules(df, start, end, float(s["tariff"]))


def model_names():
    return list(MODELS.keys())

def detector_names():
    return list(DETECTORS.keys())
