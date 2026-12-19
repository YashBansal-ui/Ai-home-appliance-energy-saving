import pandas as pd
from core.theme import badge
import streamlit as st
import core.chart as charts

st.markdown("<div class='ww-eyebrow'>⚡ Smart home dashboard</div>", unsafe_allow_html=True)

st.markdown("""<div class='ww-hero'><span class='ww-pill'>AI ENERGY INSIGHT</span>
<h2>Smarter choices. Lower energy bills.</h2><p>Find the appliances that use the most energy and see where you can save.</p></div>""",
            unsafe_allow_html=True)

c = st.columns(4)

with c[0]:st.markdown("<div class='ww-card'><div class='ww-kpi-label'>Total energy used</div><div class='ww-kpi-value'>1,234 <span class='ww-kpi-unit'>kWh</span></div></div>", unsafe_allow_html=True)
with c[1]:st.markdown("<div class='ww-card'><div class='ww-kpi-label'>Estimated bill</div><div class='ww-kpi-value'>₹ 9,876 <span class='ww-kpi-unit'>/ month</span></div></div>", unsafe_allow_html=True)
with c[2]:st.markdown("<div class='ww-card'><div class='ww-kpi-label'>Average daily usage</div><div class='ww-kpi-value'>3 <span class='ww-kpi-unit'>kWh</span></div></div>", unsafe_allow_html=True)
with c[3]:st.markdown("<div class='ww-card'><div class='ww-kpi-label'>Forecasted usage</div><div class='ww-kpi-value'>1,345 <span class='ww-kpi-unit'>kWh</span></div></div>", unsafe_allow_html=True)

st.write("")
l, r = st.columns([2, 1])
# cur, prev = metrics.slice_period(df, s, e), metrics.slice_period(df, ps, pe)
with l.container(border=True):
    st.subheader("Energy Consumption Trend")
    # cd, pdly = cur["Total"].resample("D").sum(), prev["Total"].resample("D").sum()
    # st.plotly_chart(charts.area_trend(cd, pdly), use_container_width=True)
with r.container(border=True):
    st.subheader("Appliance Breakdown")
    # t = metrics.appliance_table(df, s, e, ps, pe, cfg["tariff"])
    # st.plotly_chart(charts.donut(t["Appliance"], t["Energy (kWh)"], f"{k['total']:,.1f}<br>kWh total"), use_container_width=True)

a, b = st.columns(2)
with a.container(border=True):
    st.subheader("Recent Alerts")
    # if an.empty:
    #     st.caption("No unusual activity in the selected period.")
    # for _, row in an.iterrows():
    #     st.markdown(f"⚠️ **{row.appliance} usage spike** {badge(row.severity)}<br><span class='ww-kpi-label'>{row.date:%d %b %Y} · {row.energy_kwh:.1f} kWh · {row.pct_above:.0f}% above baseline</span>",
    #                 unsafe_allow_html=True)
with b.container(border=True):
    st.subheader("Saving Opportunity")
    # # rec = services.recs(cur, cfg["tariff"])
    # if rec:
    #     r0 = rec[0]
    #     st.markdown(f"**{r0['title']}**")
    #     st.caption(r0["reason"])
    #     st.success(f"Potential saving ≈ {r0['saving_kwh']:.1f} kWh (₹{r0['saving_rs']:,.0f}) this period")
    # else:
    #     st.caption("Select a period with appliance readings to see suggestions.")