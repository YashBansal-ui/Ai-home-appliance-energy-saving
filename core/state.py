"""Streamlit helpers: the current dataset, the period picker, page header, cache clearing."""
from __future__ import annotations
import pandas as pd
import streamlit as st
from .config import DATA_PATH
from .data import Dataset, load_dataset
from .theme import page_title
from . import settings as app_settings


@st.cache_resource(show_spinner="Loading data…")
def _load(mtime: float) -> Dataset:
    return load_dataset()


def get_dataset() -> Dataset:
    """Re-loads automatically when power_data.csv changes on disk."""
    return _load(DATA_PATH.stat().st_mtime)


def tariff() -> float:
    return app_settings.tariff()


def clear_caches():
    st.cache_data.clear()
    st.cache_resource.clear()


def period_picker(df: pd.DataFrame):
    """Date-range filter. Returns (start, end, prev_start, prev_end) as Timestamps, end date included."""
    lo, hi = df.index.min().normalize(), df.index.max().normalize()
    default = st.session_state.get("period", (max(lo, hi - pd.Timedelta(days=29)).date(), hi.date()))
    sel = st.date_input("Period", value=default, min_value=lo.date(), max_value=hi.date(), label_visibility="collapsed")
    if isinstance(sel, tuple) and len(sel) == 2:
        st.session_state["period"] = sel
        s, e = pd.Timestamp(sel[0]), pd.Timestamp(sel[1])
    else:
        s, e = pd.Timestamp(default[0]), pd.Timestamp(default[1])
    n = (e - s).days + 1
    pe = s - pd.Timedelta(days=1)
    ps = pe - pd.Timedelta(days=n - 1)
    return s, e, ps, pe


def header(title: str, subtitle: str, df: pd.DataFrame | None = None, picker: bool = True):
    """Page title (+ date picker on the right). Returns the period tuple, or None without a picker."""
    left, right = st.columns([3, 1.3])
    with left:
        page_title(title, subtitle)
    if picker and df is not None:
        with right:
            st.write("")
            return period_picker(df)
    return None
