"""
Reads the output.pkl files written by your model scripts (through prediction/Prediction.py).

    get("daily_household")  ->  {"metrics": {...}, "test_predictions": DataFrame, "future_predictions": DataFrame}
    get("hourly_appliances") -> same, but metrics / test / future are dicts keyed by appliance (shown as short names)

Names: daily_household, hourly_household, daily_appliances, hourly_appliances
"""
from __future__ import annotations
from datetime import datetime
import streamlit as st

from prediction.Prediction import OUTPUT_FILES, load_output
from .config import DATA_PATH, short_name

LABELS = {"daily_household": "Daily household", "hourly_household": "Hourly household",
          "daily_appliances": "Daily appliances", "hourly_appliances": "Hourly appliances"}
APPLIANCE_OUTPUTS = ("daily_appliances", "hourly_appliances")


@st.cache_data(show_spinner=False)
def _load(name: str, mtime: float) -> dict:
    out = load_output(name)
    if name in APPLIANCE_OUTPUTS:        # rename keys, e.g. the very long PC header -> "PC"
        for k in ("metrics", "test_predictions", "future_predictions"):
            out[k] = {short_name(a): v for a, v in out[k].items()}
    return out


def get(name: str):
    path = OUTPUT_FILES[name]
    return _load(name, path.stat().st_mtime) if path.exists() else None


def updated_at(name: str):
    path = OUTPUT_FILES[name]
    return datetime.fromtimestamp(path.stat().st_mtime) if path.exists() else None


def last_update():
    """Oldest of the four output files (None if any is missing)."""
    times = [updated_at(n) for n in OUTPUT_FILES]
    return None if None in times else min(times)


def is_stale() -> bool:
    """True when power_data.csv is newer than the predictions."""
    lu = last_update()
    return lu is None or datetime.fromtimestamp(DATA_PATH.stat().st_mtime) > lu


def next_day_kwh():
    """First predicted day of the household model (Ensemble) -> (date, kWh) or None."""
    d = get("daily_household")
    if d is None:
        return None
    row = d["future_predictions"]["Ensemble"].iloc[0]
    return d["future_predictions"].index[0], float(row)
