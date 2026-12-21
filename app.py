"""Wattwise – AI Energy Saver.   Run with:  streamlit run app.py"""
from pathlib import Path
import streamlit as st

st.set_page_config(page_title="Wattwise · AI Energy Saver", page_icon="⚡", layout="wide")

from core import forecasts
from core import recommendations as rc
from core.state import get_dataset
from core.theme import inject_css

inject_css()
st.logo(str(Path(__file__).parent / "assets" / "logo.svg"), size="large")

# ---------------------------------------------------------------- pages (title, file, icon) – add / reorder here
nav = st.navigation({
    "WORKSPACE": [
        st.Page("views/overview.py",        title="Overview",            icon=":material/dashboard:", default=True),
        st.Page("views/consumption.py",     title="Energy Consumption",  icon=":material/bar_chart:"),
        st.Page("views/appliances.py",      title="Appliance Analytics", icon=":material/electrical_services:"),
        st.Page("views/forecast.py",        title="Energy Forecast",     icon=":material/trending_up:"),
        st.Page("views/recommendations.py", title="AI Recommendations",  icon=":material/auto_awesome:"),
        st.Page("views/anomalies.py",       title="Anomaly Detection",   icon=":material/warning:"),
        st.Page("views/analysis_charts.py", title="Charts",              icon=":material/monitoring:"),
        st.Page("views/lab.py",             title="Analysis Lab",        icon=":material/science:"),
        st.Page("views/reports.py",         title="Reports",             icon=":material/description:"),
    ],
    "MANAGE": [
        st.Page("views/settings.py", title="Settings",    icon=":material/settings:"),
        st.Page("views/upload.py",   title="Data Upload", icon=":material/upload:"),
    ],
})

ds = get_dataset()
with st.sidebar:
    st.markdown(f"<div class='ww-side-note'>📂 <b>{ds.name}</b><br>{len(ds.raw):,} readings · {len(ds.appliances)} appliances</div>",
                unsafe_allow_html=True)
    last = forecasts.last_update()
    if last is None or rc.last_update() is None:
        st.markdown("<div class='ww-side-warn'>⚠ Some result files are missing.</div>", unsafe_allow_html=True)
    elif forecasts.is_stale() or rc.is_stale():
        st.markdown("<div class='ww-side-warn'>⚠ Data is newer than the predictions / anomalies.</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='ww-side-note'>🔮 Results updated {last:%d %b %Y, %H:%M}</div>", unsafe_allow_html=True)
    st.page_link("views/upload.py", label="Update data & models", icon="🔄")

nav.run()
