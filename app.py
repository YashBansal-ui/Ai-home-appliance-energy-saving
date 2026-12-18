import streamlit as st

nav = st.navigation({
    "WORKSPACE": [
        st.Page("views/overview.py", title="Overview", icon=":material/dashboard:", default=True),
        st.Page("views/consumption.py", title="Energy Consumption", icon=":material/bar_chart:"),
        st.Page("views/appliances.py", title="Appliance Analytics", icon=":material/electrical_services:"),
        st.Page("views/forecast.py", title="Energy Forecast", icon=":material/trending_up:"),
        st.Page("views/recommendations.py", title="AI Recommendations", icon=":material/auto_awesome:"),
        st.Page("views/anomalies.py", title="Anomaly Detection", icon=":material/warning:"),
        st.Page("views/reports.py", title="Reports", icon=":material/description:"),
    ],
    "MANAGE": [
        st.Page("views/settings.py", title="Settings", icon=":material/settings:"),
        st.Page("views/upload.py", title="Data Upload", icon=":material/upload:"),
    ],
})
with st.sidebar:
    st.caption(f"📂 **Data:**")
nav.run()
