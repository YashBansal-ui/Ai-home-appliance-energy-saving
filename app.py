import streamlit as st

st.set_page_config(
    page_title="AI Energy Saver",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)


def load_css(file_path):
    with open(file_path, encoding="utf-8") as f:
        css = f.read()

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )


load_css("assets/style.css")


overview = st.Page(
    "views/overview.py",
    title="Overview",
    icon="🏠",
    default=True
)

consumption = st.Page(
    "views/consumption.py",
    title="Energy Consumption",
    icon="📊"
)

appliances = st.Page(
    "views/appliances.py",
    title="Appliance Analytics",
    icon="🔌"
)

forecast = st.Page(
    "views/forecast.py",
    title="Energy Forecast",
    icon="📈"
)

recommendation = st.Page(
    "views/recommendations.py",
    title="AI Recommendations",
    icon="✨"
)

anomalies = st.Page(
    "views/anomalies.py",
    title="Anomaly Detection",
    icon="⚠️"
)

reports = st.Page(
    "views/reports.py",
    title="Reports",
    icon="📄"
)

settings = st.Page(
    "views/settings.py",
    title="Settings",
    icon="⚙️"
)

upload = st.Page(
    "views/upload.py",
    title="Data Upload",
    icon="📤"
)


# NAVIGATION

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




# =================================
# RUN APPLICATION
# =================================

pg.run()