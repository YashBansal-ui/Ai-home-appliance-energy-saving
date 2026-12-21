import pandas as pd
import streamlit as st
from core import charts, forecasts
from core import recommendations as rc
from core.state import get_dataset, header, tariff
from core.theme import badge, footer, kpi

ds, rate = get_dataset(), tariff()
s, e, ps, pe = header("Anomaly Detection", "Days when the household or an appliance used much more than normal (your IsolationForest module).",
                      ds.hourly)

if rc.last_update() is None:
    st.warning("The anomaly files are missing. Open **Data Upload → Update predictions** to create them.")
elif rc.is_stale():
    st.warning("The data file is newer than the anomaly files. Open **Data Upload → Update predictions** to refresh them.")


def summary_cards(an: pd.DataFrame):
    extra = float(an["Excess_kWh"].sum()) if len(an) else 0.0
    c = st.columns(4)
    with c[0]: kpi("Anomalies", f"{len(an)}", "")
    with c[1]: kpi("Household days", f"{int((an['Scope'] == 'Household').sum()) if len(an) else 0}", "")
    with c[2]: kpi("Appliance days", f"{int((an['Scope'] == 'Appliance').sum()) if len(an) else 0}", "")
    with c[3]: kpi("Extra energy", f"₹{extra * rate:,.0f}", "", note=f"{extra:,.1f} kWh above normal")
    st.write("")


def alert_list(an: pd.DataFrame, key: str):
    """Filters + the alert list + timeline for one table of anomalies."""
    c1, c2, c3 = st.columns(3)
    scope = c1.selectbox("Show", ["Household and appliances", "Household only", "Appliances only"], key=f"{key}_scope")
    level = c2.selectbox("Priority", ["All priorities", "Critical", "High", "Medium", "Low"], key=f"{key}_level")
    order = c3.selectbox("Sort by", ["Newest first", "Highest % first"], key=f"{key}_order")
    view = an
    if scope == "Household only":
        view = view[view.Scope == "Household"]
    elif scope == "Appliances only":
        view = view[view.Scope == "Appliance"]
    if level != "All priorities":
        view = view[view.Priority == level]
    view = view.sort_values("Percentage_Higher", ascending=False) if order == "Highest % first" else view.sort_values("Date", ascending=False)

    left, right = st.columns([2, 1])
    with left.container(border=True):
        st.subheader("Alerts")
        st.caption(f"{len(view)} shown. Priority: Critical > 100% above normal, High > 70%, Medium > 10%.")
        if view.empty:
            st.caption("Nothing to show.")
        for _, x in view.head(40).iterrows():
            a, b = st.columns([5, 1])
            a.markdown(f"⚠️ **{x.Appliance}**<br><span class='ww-kpi-label'>{x.Message}</span>", unsafe_allow_html=True)
            b.markdown(badge(x.Priority), unsafe_allow_html=True)
            st.divider()
        if len(view) > 40:
            st.caption(f"Showing the first 40 of {len(view)}. Download the CSV for all of them.")
        st.download_button("⬇ Download CSV", view.drop(columns="Message").to_csv(index=False).encode(), f"{key}_anomalies.csv",
                           "text/csv", key=f"{key}_csv")
    with right.container(border=True):
        st.subheader("By appliance")
        if view.empty:
            st.caption("None")
        else:
            st.plotly_chart(charts.bar_series(view.Appliance.value_counts().head(15), ytitle="anomalies"), width="stretch")
    if not view.empty:
        with st.container(border=True):
            st.subheader("Timeline")
            st.plotly_chart(charts.anomaly_timeline(view), width="stretch")


tab_hist, tab_pred = st.tabs(["Past (selected period)", "Predicted (coming days)"])

with tab_hist:
    hist = rc.anomalies("historical")
    hist = hist[(hist.Date >= s) & (hist.Date <= e)]
    summary_cards(hist)
    alert_list(hist, "hist")

with tab_pred:
    pred = rc.anomalies("predicted")
    future = forecasts.get("daily_household")
    if pred.empty:
        when = ""
        if future is not None:
            idx = future["future_predictions"].index
            when = f" for {idx.min():%d %b} – {idx.max():%d %b %Y}"
        st.success(f"**No anomalies predicted**{when}. Both the household forecast (7 days) and the appliance forecasts (3 days) "
                   "stay within normal usage.")
    else:
        summary_cards(pred)
        alert_list(pred, "pred")
    st.caption("Predicted anomalies do not depend on the period filter at the top.")
footer(ds.name)
