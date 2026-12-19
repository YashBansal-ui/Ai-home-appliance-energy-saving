import streamlit as st
import pandas as pd
from core.theme import badge, footer, kpi
from core import services
from core.state import get_settings

st.markdown("<div class='ww-eyebrow'>Detection</div>", unsafe_allow_html=True)
st.title("Anomaly Detection")

df, report = services.get_data()
settings = get_settings()
min_d, max_d = services.get_date_bounds(df)

c1, c2, c3 = st.columns([1,1,1])
with c1:
    start = st.date_input("From", value=max((max_d - pd.Timedelta(days=29)).date(), min_d.date()),
                          min_value=min_d.date(), max_value=max_d.date(), key="an_start")
with c2:
    end = st.date_input("To", value=max_d.date(), min_value=min_d.date(), max_value=max_d.date(), key="an_end")
with c3:
    detector = st.selectbox("Detector", services.detector_names(),
                            index=services.detector_names().index(settings.get("anomaly_model","Sklearn Isolation Forest"))
                            if settings.get("anomaly_model") in services.detector_names() else 0)
if pd.Timestamp(start) > pd.Timestamp(end):
    start, end = end, start

# run selected detector (override setting for this view)
settings_local = dict(settings)
from ml.anomaly import detect as detect_anomalies
an = detect_anomalies(detector, df, start, end,
                      moderate_pct=float(settings.get("anomaly_moderate_pct",30)),
                      high_pct=float(settings.get("anomaly_high_pct",100)),
                      window_days=int(settings.get("anomaly_window_days",14)))

# also show ground-truth labels count for context
from ml.anomaly import detect_from_labels
labels = detect_from_labels(df, start, end)

c = st.columns(4)
with c[0]: kpi("Detected anomalies", str(len(an)), "", note=f"Detector: {detector}")
with c[1]: kpi("High severity", str(int((an['severity']=='High').sum()) if not an.empty else 0), "", note="Needs attention")
with c[2]: kpi("Labelled (dataset)", str(len(labels)), "", note="From Anomaly_Flag ground truth")
with c[3]:
    top = an['appliance'].value_counts().index[0] if not an.empty else "-"
    kpi("Most flagged appliance", str(top), "", note="In selected period")

st.write("")
f1, f2 = st.columns([1,2])
with f1:
    sev_filter = st.multiselect("Severity filter", ["High","Medium","Low"], default=["High","Medium","Low"])
with f2:
    app_filter = st.multiselect("Appliance filter", sorted(an['appliance'].unique().tolist()) if not an.empty else [])

view = an.copy()
if not view.empty:
    if sev_filter:
        view = view[view['severity'].isin(sev_filter)]
    if app_filter:
        view = view[view['appliance'].isin(app_filter)]

with st.container(border=True):
    st.subheader("Detected anomalies")
    if view.empty:
        st.caption("No anomalies match the current filters.")
    else:
        show = view.copy()
        show["date"] = pd.to_datetime(show["date"]).dt.strftime("%Y-%m-%d")
        st.dataframe(
            show.rename(columns={"date":"Date","appliance":"Appliance","energy_kwh":"Energy (kWh)",
                                 "expected_kwh":"Baseline (kWh)","pct_above":"% Above baseline","severity":"Severity"}),
            use_container_width=True, hide_index=True,
            column_config={
                "Energy (kWh)": st.column_config.NumberColumn(format="%.3f"),
                "Baseline (kWh)": st.column_config.NumberColumn(format="%.3f"),
                "% Above baseline": st.column_config.NumberColumn(format="%.1f%%"),
            },
        )

with st.container(border=True):
    st.subheader("Ground-truth labelled anomalies (from dataset)")
    if labels.empty:
        st.caption("No labelled anomalies in this period (or dataset has no Anomaly_Flag column).")
    else:
        show2 = labels.copy()
        show2["date"] = pd.to_datetime(show2["date"]).dt.strftime("%Y-%m-%d")
        st.dataframe(show2.rename(columns={"date":"Date","appliance":"Appliance","energy_kwh":"Energy (kWh)","severity":"Severity"}),
                     use_container_width=True, hide_index=True)

st.info("Anomaly logic lives in `ml/anomaly.py`. To plug in your own model, add a detector function and register it in `DETECTORS` (keep the same output columns).")
footer(f"{report.get('source','dataset')}")
