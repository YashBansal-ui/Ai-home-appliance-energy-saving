"""Loads the CSS files from /css and draws small HTML components (they only use class names; styling is in css/)."""
import streamlit as st
from .config import CSS_DIR


def inject_css():
    css = "\n".join(p.read_text() for p in sorted(CSS_DIR.glob("*.css")))
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def kpi(label: str, value: str, unit: str = "", delta: float | None = None, lower_is_better: bool = True, note: str = ""):
    extra = ""
    if delta is not None:
        up = delta >= 0
        cls = "ww-up" if (up and lower_is_better) or (not up and not lower_is_better) else "ww-down"
        extra = (f"<span class='{cls}'>{'↗' if up else '↘'} {abs(delta):.1f}%</span> "
                 f"<span class='ww-kpi-label'>vs. previous period</span>")
    elif note:
        extra = f"<span class='ww-kpi-label'>{note}</span>"
    st.markdown(f"<div class='ww-card'><div class='ww-kpi-label'>{label}</div>"
                f"<div class='ww-kpi-value'>{value} <span class='ww-kpi-unit'>{unit}</span></div>{extra}</div>",
                unsafe_allow_html=True)


def badge(level: str) -> str:
    return f"<span class='ww-badge-{level}'>{level}</span>"


def page_title(title: str, subtitle: str = ""):
    st.markdown(f"<h1 class='ww-title'>{title}</h1><p class='ww-sub'>{subtitle}</p>", unsafe_allow_html=True)


def footer(source: str = ""):
    st.markdown(f"<div class='ww-foot'>Wattwise · My Smart Home &nbsp;|&nbsp; Data: {source} · Not connected to a live meter</div>",
                unsafe_allow_html=True)
