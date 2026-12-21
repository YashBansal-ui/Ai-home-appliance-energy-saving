"""
Bridge between the website and YOUR Recommendation module (Recommendation/).

    items(kind)      recommendations as structured items   (Recommendation.recomendation_Main.get_*_recommendation_items)
    texts(kind)      the same as plain text                (get_*_recommendations)
    anomalies(kind)  every anomaly in the CSVs as one table (+ your message wording, priority)
    kind is "historical" or "predicted"

The anomaly CSVs are written by the scripts in Recommendation/anomly_detection/ (the Update button runs them).
"""
from __future__ import annotations
import random
from datetime import datetime
import pandas as pd
import streamlit as st

from Recommendation import recomendation_Main as rec        # also puts Recommendation/ on sys.path
from Recommendation.project_paths import short_name
from recommend import priority as _priority
from anomly_prepare import historical_reco, predicto_reco
from .config import DATA_PATH

FILES = {
    "Historical anomalies – household":  _priority.HISTORICAL_DIR / "total_daily_anomalies.csv",
    "Historical anomalies – appliances": _priority.HISTORICAL_DIR / "appliance_anomalies.csv",
    "Predicted anomalies – household":   _priority.PREDICTED_DIR / "predicted_total_daily_anomalies.csv",
    "Predicted anomalies – appliances":  _priority.PREDICTED_DIR / "predicted_appliance_daily_anomalies.csv",
}
COLUMNS = ["Date", "Scope", "Appliance", "Actual_kWh", "Reference_Average_kWh", "Reference_Type",
           "Excess_kWh", "Percentage_Higher", "Anomaly_Score", "Priority", "Message"]


# ------------------------------------------------------------------ freshness
def signature() -> tuple:
    """Changes whenever one of the CSVs changes (used as a cache key)."""
    return tuple(p.stat().st_mtime if p.exists() else 0.0 for p in FILES.values())


def updated_at(path):
    return datetime.fromtimestamp(path.stat().st_mtime) if path.exists() else None


def last_update():
    times = [updated_at(p) for p in FILES.values()]
    return None if None in times else min(times)


def is_stale() -> bool:
    """True when power_data.csv is newer than the anomaly files."""
    last = last_update()
    return last is None or datetime.fromtimestamp(DATA_PATH.stat().st_mtime) > last


# ------------------------------------------------------------------ anomalies
@st.cache_data(show_spinner=False)
def _anomalies(kind: str, sig: tuple) -> pd.DataFrame:
    house, appliances = _priority.historical_priority() if kind == "historical" else _priority.predicted_priority()
    reco = historical_reco if kind == "historical" else predicto_reco
    frames = []
    for df, scope in ((house, "Household"), (appliances, "Appliance")):
        if df.empty:
            continue
        d = df.copy()
        if scope == "Household":
            d["Appliance"] = "Household"
        d["Appliance"] = d["Appliance"].map(short_name)
        d["Scope"] = scope
        d["Date"] = pd.to_datetime(d["Date"])
        d["Priority"] = d["Percentage_Higher"].map(rec.priority_label)
        subject = "the household" if scope == "Household" else "Appliance"
        d["Message"] = [reco.format_message(row, subject) for _, row in d.iterrows()]       # your wording
        frames.append(d[COLUMNS])
    if not frames:
        return pd.DataFrame(columns=COLUMNS)
    return pd.concat(frames).sort_values("Date", ascending=False).reset_index(drop=True)


def anomalies(kind: str) -> pd.DataFrame:
    return _anomalies(kind, signature())


# ------------------------------------------------------------------ recommendations
@st.cache_data(show_spinner=False)
def _items(kind: str, seed: int, sig: tuple) -> list:
    random.seed(seed)                      # your module picks 3 random tips; the seed keeps them stable between reruns
    fn = rec.get_historical_recommendation_items if kind == "historical" else rec.get_predicted_recommendation_items
    return fn()


def items(kind: str, seed: int = 0) -> list:
    return _items(kind, seed, signature())


def texts(kind: str, seed: int = 0) -> list:
    return [rec.item_to_text(i) for i in items(kind, seed)]


def advice(kind: str, seed: int = 0) -> list:
    """Only the anomaly-based recommendations (no tips / warnings)."""
    return [i for i in items(kind, seed) if i["type"] in ("household", "appliance")]
