import pandas as pd
import streamlit as st
from analysis.anomalies import appliance_anomaly_analysis
from core import charts, metrics, services
from core.state import get_dataset, header
from core.theme import badge, footer, kpi

ds = get_dataset()
s, e, ps, pe = header("Anomaly Detection", "Review unusual appliance activity against typical load.", ds.hourly)

# Labels only exist if the data file has Anomaly_Flag / Anomaly_Appliance columns.
if ds.has_labels:
    source = st.radio("Source", ["Dataset labels", "Model detection"], horizontal=True)
else:
    source = "Model detection"
    st.caption("The data file has no anomaly labels, so readings are checked with the model in `insights/anomaly.py`.")

an_all = services.get_anomalies(ds, source)
an = an_all[(an_all.timestamp >= s) & (an_all.timestamp < e + pd.Timedelta(days=1))]

if source == "Model detection" and ds.has_labels:                       # score the detector against the labels
    ev = services.anomaly_eval(ds, ds.key)
    c = st.columns(4)
    with c[0]: kpi("Precision", f"{ev['precision'] * 100:.0f}", "%", note="flags that were real")
    with c[1]: kpi("Recall", f"{ev['recall'] * 100:.0f}", "%", note=f"{ev['true_positives']} of {ev['labelled']} labelled")
    with c[2]: kpi("F1", f"{ev['f1']:.2f}", "", note="vs. dataset labels")
    with c[3]: kpi("Flags", f"{ev['detected']}", "", note="whole dataset")
    st.write("")

left, right = st.columns([2, 1])
with left.container(border=True):
    st.subheader("Usage Alerts")
    st.caption(f"{len(an)} anomalies in the selected period. Severity = reading ÷ the appliance's typical active load.")
    sev = st.selectbox("Severity", ["All severities", "High", "Moderate", "Low"], label_visibility="collapsed")
    view = an if sev == "All severities" else an[an.severity == sev]
    if view.empty:
        st.caption("Nothing unusual found.")
    for _, x in view.head(40).iterrows():
        a, b = st.columns([5, 1])
        a.markdown(f"⚠️ **{x.appliance} usage spike**<br><span class='ww-kpi-label'>{x.timestamp:%d %b %Y, %H:%M} · "
                   f"{x.power_w:,.0f} W · {x.x_typical:.1f}× its typical {x.typical_w:,.0f} W</span>", unsafe_allow_html=True)
        b.markdown(badge(x.severity), unsafe_allow_html=True)
        st.divider()
with right.container(border=True):
    st.subheader("By appliance")
    if source == "Dataset labels":
        summary = appliance_anomaly_analysis(metrics.slice_raw(ds.raw, s, e))          # your function
        st.caption("from `appliance_anomaly_analysis`")
        if len(summary):
            st.plotly_chart(charts.bar_series(summary["Anomaly_Count"], ytitle="count"), width="stretch")
        else:
            st.caption("None")
    elif len(an):
        st.plotly_chart(charts.bar_series(an.appliance.value_counts(), ytitle="count"), width="stretch")
if len(an):
    with st.container(border=True):
        st.subheader("Timeline")
        st.plotly_chart(charts.anomaly_scatter(an), width="stretch")
footer(ds.name)
