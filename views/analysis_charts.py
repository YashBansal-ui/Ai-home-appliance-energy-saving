"""Your charts from the Final_Analysis project (matplotlib / seaborn), drawn live from the current data."""
import streamlit as st
from analysis import appliance_visualizations as aviz
from analysis import visualizations as viz
from analysis.consumption import appliance_consumption_analysis, appliance_usage_frequency
from analysis.daily_analysis import create_daily_analysis
from analysis.monthly_analysis import create_monthly_analysis
from analysis.patterns import appliance_correlation_analysis, appliance_hourly_patterns
from analysis.seasonal_analysis import create_seasonal_analysis
from analysis.time_analysis import create_hourly_analysis, create_weekly_analysis
from core import recommendations as rc
from core.render import fig_to_png
from core.state import get_dataset
from core.theme import footer, page_title

ds = get_dataset()
page_title("Charts", "Your analysis charts for the whole dataset. They redraw automatically when the data changes.")


@st.cache_resource(show_spinner="Drawing household charts…")
def household_figures(_ds, key):
    raw = _ds.raw
    daily = create_daily_analysis(raw)
    _, weekly = create_weekly_analysis(raw)
    _, seasonal = create_seasonal_analysis(raw)
    return {
        "Daily consumption": viz.plot_daily_consumption(daily),
        "Hourly consumption": viz.plot_hourly_consumption(create_hourly_analysis(raw)),
        "Weekday vs weekend": viz.plot_weekly_comparison(weekly),
        "Monthly consumption": viz.plot_monthly_consumption(create_monthly_analysis(raw)),
        "Seasonal consumption": viz.plot_seasonal_consumption(seasonal),
        "Power distribution": viz.plot_consumption_distribution(raw),
        "Power box plot": viz.plot_power_boxplot(raw),
        "Daily calendar": viz.plot_daily_calendar(daily),
    }


@st.cache_resource(show_spinner="Drawing appliance charts…")
def appliance_figures(_ds, key, anomaly_sig):
    raw, apps = _ds.raw, _ds.appliances
    return {
        "Appliance comparison": aviz.plot_appliance_comparison(appliance_consumption_analysis(raw, apps)),
        "Usage frequency": aviz.plot_usage_frequency(appliance_usage_frequency(raw, apps)),
        "Appliance correlation": aviz.plot_correlation_heatmap(appliance_correlation_analysis(raw, apps)),
        "Anomalies by appliance": aviz.plot_anomaly_summary(     # from the Recommendation module
            rc.anomalies("historical")["Appliance"].value_counts().to_frame("Anomaly_Count")),
    }


def show(title, fig, key):
    with st.container(border=True):
        st.subheader(title)
        if fig is None:
            st.caption("Nothing to show.")
            return
        st.pyplot(fig)
        st.download_button("⬇ Download PNG", fig_to_png(fig), f"{key}.png", "image/png", key=f"png_{key}")


tab_house, tab_app = st.tabs(["Household", "Appliances"])
with tab_house:
    for name, fig in household_figures(ds, ds.key).items():
        show(name, fig, name.lower().replace(" ", "_"))

with tab_app:
    for name, fig in appliance_figures(ds, ds.key, rc.signature()).items():
        show(name, fig, name.lower().replace(" ", "_"))
    st.subheader("Hourly load pattern of one appliance")
    pick = st.selectbox("Appliance", ds.appliances, key="chart_app")
    fig = aviz.plot_hourly_appliance(appliance_hourly_patterns(ds.raw, ds.appliances), pick)
    show(f"Hourly load pattern – {pick}", fig, f"hourly_{pick}")
footer(ds.name)
