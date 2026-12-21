import pandas as pd
import streamlit as st
from core import charts, forecasts, metrics
from core import recommendations as rc
from core.state import get_dataset, header, tariff
from core.theme import badge, footer, kpi

ds, rate = get_dataset(), tariff()
df = ds.hourly

st.markdown("<div class='ww-eyebrow'>⚡ Smart home dashboard</div>", unsafe_allow_html=True)
s, e, ps, pe = header("Energy Overview", "Monitor your home's energy use, costs, and savings in one place.", df)

st.markdown("""<div class='ww-hero'><span class='ww-pill'>AI ENERGY INSIGHT</span>
<h2>Smarter choices. Lower energy bills.</h2><p>Find the appliances that use the most energy and see where you can save.</p></div>""",
            unsafe_allow_html=True)

k = metrics.kpis(df, s, e, ps, pe, rate)
nxt = forecasts.next_day_kwh()                       # from your trained daily model
c = st.columns(4)
with c[0]: kpi("Total Energy", f"{k['total']:,.1f}", "kWh", k["total_delta"])
with c[1]: kpi("Estimated Bill", f"₹{k['bill']:,.0f}", "", k["bill_delta"])
with c[2]: kpi("Average Daily Usage", f"{k['avg_daily']:,.1f}", "kWh/day", k["avg_delta"])
with c[3]:
    if nxt:
        kpi("Next-Day Prediction", f"{nxt[1]:,.1f}", "kWh", note=f"Forecast for {nxt[0]:%d %b} · ≈ ₹{nxt[1] * rate:,.0f}")
    else:
        kpi("Next-Day Prediction", "—", "", note="Run the update on the Data Upload page")

st.write("")
left, right = st.columns([2, 1])
cur, prev = metrics.slice_period(df, s, e), metrics.slice_period(df, ps, pe)
with left.container(border=True):
    st.subheader("Energy Consumption Trend")
    st.plotly_chart(charts.area_trend(cur["Total"].resample("D").sum(), prev["Total"].resample("D").sum()), width="stretch")
with right.container(border=True):
    st.subheader("Appliance Breakdown")
    t = metrics.appliance_table(df, s, e, ps, pe, rate)
    st.plotly_chart(charts.donut(t["Appliance"], t["Energy (kWh)"], f"{k['total']:,.1f}<br>kWh total"), width="stretch")

a, b = st.columns(2)
hist = rc.anomalies("historical")
hist = hist[(hist.Date >= s) & (hist.Date <= e)]
pred = rc.anomalies("predicted")
with a.container(border=True):
    st.subheader("Recent Alerts")
    if hist.empty:
        st.caption("No unusual activity in the selected period.")
    for _, row in hist.head(3).iterrows():
        st.markdown(f"⚠️ **{row.Appliance} usage spike** {badge(row.Priority)}<br><span class='ww-kpi-label'>"
                    f"{row.Date:%d %b %Y} · {row.Actual_kWh:.1f} kWh · {row.Percentage_Higher:.0f}% above normal</span>",
                    unsafe_allow_html=True)
    if pred.empty:
        st.caption("🔮 No unusual usage predicted for the coming days.")
    for _, row in pred.sort_values("Percentage_Higher", ascending=False).head(2).iterrows():   # biggest first
        st.markdown(f"🔮 **Predicted: {row.Appliance}** {badge(row.Priority)}<br><span class='ww-kpi-label'>"
                    f"{row.Date:%d %b %Y} · {row.Actual_kWh:.1f} kWh · {row.Percentage_Higher:.0f}% above normal</span>",
                    unsafe_allow_html=True)
with b.container(border=True):
    st.subheader("Saving Opportunity")
    advice = rc.advice("predicted") or rc.advice("historical")           # upcoming problems first, else the biggest past one
    if advice:
        top = advice[0]
        st.markdown(f"**{'Household' if top['type'] == 'household' else top['appliance']}** · {top['date']}")
        st.caption(top["message"])
        if top["excess_kwh"] is not None:
            st.success(f"That day used {top['excess_kwh']:.1f} kWh (≈ ₹{top['excess_kwh'] * rate:,.0f}) more than normal")
    else:
        tips = [i for i in rc.items("historical") if i["type"] == "tip"]
        st.markdown("**Tip**")
        st.caption(tips[0]["message"] if tips else "Run the update on the Data Upload page to get recommendations.")
footer(ds.name)
