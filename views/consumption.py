import pandas as pd
import streamlit as st
from core import charts, metrics
from core.state import get_dataset, header, tariff
from core.theme import footer, kpi

ds, rate = get_dataset(), tariff()
df = ds.hourly
s, e, ps, pe = header("Energy Consumption", "Explore usage patterns and compare them with the preceding period.", df)

k = metrics.kpis(df, s, e, ps, pe, rate)
peak_w, peak_t = metrics.peak_demand(metrics.slice_raw(ds.raw, s, e))
c = st.columns(4)
with c[0]: kpi("Total Energy", f"{k['total']:,.1f}", "kWh", k["total_delta"])
with c[1]: kpi("Estimated Bill", f"₹{k['bill']:,.0f}", "", k["bill_delta"])
with c[2]: kpi("Average Daily Usage", f"{k['avg_daily']:,.1f}", "kWh/day", k["avg_delta"])
with c[3]: kpi("Peak Demand", f"{peak_w:,.0f}", "W", note=f"{peak_t:%d %b, %H:%M}" if peak_t is not None else "")

st.write("")
cur, prev = metrics.slice_period(df, s, e), metrics.slice_period(df, ps, pe)
with st.container(border=True):
    st.subheader("Historical Consumption")
    st.caption(f"{k['total']:,.1f} kWh selected · {k['prev_total']:,.1f} kWh in the previous period")
    gran = st.radio("Granularity", ["Daily", "Weekly", "Monthly"], horizontal=True, label_visibility="collapsed")
    fn = {"Daily": metrics.daily, "Weekly": metrics.weekly, "Monthly": metrics.monthly}[gran]
    st.plotly_chart(charts.bar_compare(fn(cur)["Total"], fn(prev)["Total"]), width="stretch")

with st.container(border=True):
    st.subheader("Hourly Usage Heatmap")
    st.caption("kWh per 2-hour block, last 10 dates up to the end of the selected period.")
    st.plotly_chart(charts.heatmap(metrics.hourly_heatmap(df[:e + pd.Timedelta(days=1)])), width="stretch")
footer(ds.name)
