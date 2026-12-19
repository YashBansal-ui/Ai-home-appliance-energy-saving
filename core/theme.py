"""CSS + small HTML components for the Wattwise look (navy / teal / white).

This is the ONLY place UI CSS lives. app.py injects it once via inject_css().
"""
import streamlit as st

CSS = """
<style>
.block-container {padding-top: 2rem; max-width: 1200px;}
[data-testid="stSidebar"] {background:#0B2545;}
[data-testid="stSidebar"] * {color:#E2E8F0;}
[data-testid="stSidebarNav"] a, [data-testid="stSidebar"] a {border-radius:10px;}
[data-testid="stSidebar"] a[aria-current="page"] {background:rgba(45,212,191,.15);}
[data-testid="stSidebar"] a[aria-current="page"] * {color:#2DD4BF !important; font-weight:600;}
.ww-title {font-size:2rem; font-weight:800; color:#0B2545; margin:0; padding:0;}
.ww-sub {color:#64748B; font-size:.85rem; margin:.1rem 0 1rem 0;}
.ww-eyebrow {color:#14B8A6; font-size:.65rem; font-weight:700; letter-spacing:.12em; text-transform:uppercase;}
.ww-card {background:#fff; border:1px solid #E5EAF1; border-radius:14px; padding:14px 16px; box-shadow:0 1px 3px rgba(11,37,69,.06);}
.ww-kpi-label {color:#64748B; font-size:.75rem;}
.ww-kpi-value {color:#0B2545; font-size:1.7rem; font-weight:800; line-height:1.2;}
.ww-kpi-unit {color:#64748B; font-size:.8rem; font-weight:500;}
.ww-up {color:#B45309; background:#FEF3C7; border-radius:6px; padding:1px 6px; font-size:.7rem; font-weight:600;}
.ww-down {color:#047857; background:#D1FAE5; border-radius:6px; padding:1px 6px; font-size:.7rem; font-weight:600;}
.ww-hero {background:linear-gradient(120deg,#0B3D3A,#0F5F57); border-radius:16px; padding:22px 26px; color:#fff; margin-bottom:1rem;}
.ww-hero h2 {color:#fff; margin:.3rem 0; font-size:1.5rem;}
.ww-hero p {color:#B7E4DE; margin:0; font-size:.85rem;}
.ww-pill {display:inline-block; background:rgba(255,255,255,.12); border:1px solid rgba(255,255,255,.25); border-radius:99px; padding:2px 10px; font-size:.65rem; font-weight:700; letter-spacing:.08em;}
.ww-badge-High {background:#FEE2E2; color:#B91C1C; border-radius:99px; padding:2px 10px; font-size:.72rem; font-weight:600;}
.ww-badge-Medium, .ww-badge-Moderate {background:#FEF3C7; color:#B45309; border-radius:99px; padding:2px 10px; font-size:.72rem; font-weight:600;}
.ww-badge-Low {background:#D1FAE5; color:#047857; border-radius:99px; padding:2px 10px; font-size:.72rem; font-weight:600;}
.ww-foot {color:#94A3B8; font-size:.7rem; margin-top:1.5rem; border-top:1px solid #E5EAF1; padding-top:.6rem;}
div[data-testid="stVerticalBlockBorderWrapper"] {border-radius:14px;}
[data-testid="stMetric"] {background:#fff; border:1px solid #E5EAF1; border-radius:14px; padding:12px;}
[data-testid="stMetricLabel"] {color:#64748B; font-size:.75rem;}
[data-testid="stMetricValue"] {color:#0B2545; font-weight:800;}
.stButton > button {border-radius:9px;}
.stAlert {border-radius:12px;}
h1 {color:#0B2545; font-weight:800;}
h2, h3 {color:#173B63;}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def kpi(label: str, value: str, unit: str = "", delta: float | None = None,
        lower_is_better: bool = True, note: str = ""):
    d = ""
    if delta is not None:
        up = delta >= 0
        cls = "ww-up" if (up and lower_is_better) or (not up and not lower_is_better) else "ww-down"
        arrow = "+" if up else "-"
        d = (f"<span class='{cls}'>{arrow} {abs(delta):.1f}%</span> "
             "<span class='ww-kpi-label'>vs. previous period</span>")
    elif note:
        d = f"<span class='ww-kpi-label'>{note}</span>"
    st.markdown(
        f"<div class='ww-card'><div class='ww-kpi-label'>{label}</div>"
        f"<div class='ww-kpi-value'>{value} <span class='ww-kpi-unit'>{unit}</span></div>{d}</div>",
        unsafe_allow_html=True,
    )


def badge(level: str) -> str:
    return f"<span class='ww-badge-{level}'>{level}</span>"


def footer(source: str):
    st.markdown(
        f"<div class='ww-foot'>Wattwise - My Smart Home &nbsp;|&nbsp; Data source: {source} "
        "&nbsp;|&nbsp; Not connected to a live meter</div>",
        unsafe_allow_html=True,
    )
