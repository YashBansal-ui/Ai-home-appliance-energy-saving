"""Session-state helpers."""
import copy
import streamlit as st
from .config import DEFAULT_SETTINGS


def init_state():
    st.session_state.setdefault("settings", copy.deepcopy(DEFAULT_SETTINGS))
    st.session_state.setdefault("data_source", "Bundled sample dataset")
    st.session_state.setdefault("uploaded_df", None)  # canonical df or None


def get_settings() -> dict:
    init_state()
    return st.session_state["settings"]


def update_settings(**kwargs):
    init_state()
    st.session_state["settings"].update(kwargs)
