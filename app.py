"""Wattwise - AI Energy Saver (Streamlit). UI styling lives only in core/theme.py."""
import streamlit as st

st.set_page_config(
    page_title="Wattwise - AI Energy Saver",
    page_icon=":bolt:",
    layout="wide",
    initial_sidebar_state="expanded",
)

from core.theme import inject_css
from core.state import init_state

init_state()
inject_css()

overview = st.Page("views/overview.py", title="Overview", icon=":material/home:", default=True)
consumption = st.Page("views/consumption.py", title="Energy Consumption", icon=":material/bar_chart:")
appliances = st.Page("views/appliances.py", title="Appliance Analytics", icon=":material/devices:")
forecast = st.Page("views/forecast.py", title="Energy Forecast", icon=":material/trending_up:")
recommendation = st.Page("views/recommendations.py", title="AI Recommendations", icon=":material/lightbulb:")
anomalies = st.Page("views/anomalies.py", title="Anomaly Detection", icon=":material/warning:")
reports = st.Page("views/reports.py", title="Reports", icon=":material/description:")
settings = st.Page("views/settings.py", title="Settings", icon=":material/settings:")
upload = st.Page("views/upload.py", title="Data Upload", icon=":material/upload:")

pg = st.navigation({
    "WORKSPACE": [overview, consumption, appliances, forecast, recommendation, anomalies, reports],
    "MANAGE": [settings, upload],
})
pg.run()
