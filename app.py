import streamlit as st

st.set_page_config(
    page_title="WattWise | AI Energy Saver",
    page_icon="⚡",
    layout="wide"
)

# Custom styling
st.markdown("""
<style>
.stApp {
    background-color: #F1F6FA;
}

[data-testid="stSidebar"] {
    background-color: #0B2545;
}

[data-testid="stSidebar"] * {
    color: white;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border-radius: 15px;
}
</style>
""", unsafe_allow_html=True)

# Sidebar branding
with st.sidebar:
    st.markdown("""
    <h2 style="color:#32D6C0;">⚡ WattWise.</h2>
    <p style="color:white;">AI ENERGY SAVER</p>
    """, unsafe_allow_html=True)

# Pages
overview = st.Page("views/overview.py", title="Overview", icon="🏠", default=True)

consumption = st.Page("views/consumption.py", title="Energy Consumption", icon="📊")

appliances = st.Page("views/appliances.py", title="Appliance Analytics", icon="🔌")

forecast = st.Page("views/forecast.py", title="Energy Forecast", icon="📈")

recommendation = st.Page("views/recommendations.py", title="AI Recommendations", icon="✨")

anomalies = st.Page("views/anomalies.py", title="Anomaly Detection", icon="⚠️")

reports = st.Page("views/reports.py", title="Reports", icon="📄")

settings = st.Page("views/settings.py", title="Settings", icon="⚙️")

upload = st.Page("views/upload.py", title="Data Upload", icon="📤")

# Navigation
pg = st.navigation({
    "WORKSPACE": [
        overview,
        consumption,
        appliances,
        forecast,
        recommendation,
        anomalies,
        reports
    ],
    "MANAGE": [
        settings,
        upload
    ]
})

pg.run()