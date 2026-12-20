"""Cached glue between the pages and insights/."""
import pandas as pd
import streamlit as st
from insights import anomaly, recommender


@st.cache_data(show_spinner="Scanning readings for anomalies…")
def anomalies(_ds, key: str, source: str) -> pd.DataFrame:
    """source: 'Dataset labels' or 'Model detection'. `key` makes the cache refresh when the data changes."""
    if source == "Dataset labels":
        return anomaly.labelled(_ds.raw, _ds.appliances)
    return anomaly.detect(_ds.raw, _ds.appliances)


@st.cache_data(show_spinner=False)
def anomaly_eval(_ds, key: str) -> dict:
    return anomaly.evaluate(anomaly.detect(_ds.raw, _ds.appliances), anomaly.labelled(_ds.raw, _ds.appliances))


def default_source(ds) -> str:
    return "Dataset labels" if ds.has_labels else "Model detection"


def get_anomalies(ds, source=None):
    return anomalies(ds, ds.key, source or default_source(ds))


def recs(df_period: pd.DataFrame, tariff: float):
    return recommender.recommend(df_period, tariff)
