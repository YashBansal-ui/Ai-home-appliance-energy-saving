import streamlit as st
import pandas as pd
import core.chart as charts
from core.theme import badge, footer, kpi
from core import services
from analysis.metrics import pct_change, previous_period, filter_range

st.markdown("<div class='ww-eyebrow'>Smart home dashboard</div>", unsafe_allow_html=True)
st.markdown(
    """<div class='ww-hero'><span class='ww-pill'>AI ENERGY INSIGHT</span>
    <h2>Smarter choices. Lower energy bills.</h2>
    <p>Find the appliances that use the most energy and see where you can save.</p></div>""",
    unsafe_allow_html=True,
)

df, report = services.get_data()
min_d, max_d = services.get_date_bounds(df)

# default to last 30 days in data
default_end = max_d.date()
default_start = max((max_d - pd.Timedelta(days=29)).date(), min_d.date())
c1, c2 = st.columns([1, 1])
with c1:
    start = st.date_input("From", value=default_start, min_value=min_d.date(), max_value=max_d.date(), key="ov_start")
with c2:
    end = st.date_input("To", value=default_end, min_value=min_d.date(), max_value=max_d.date(), key="ov_end")
if pd.Timestamp(start) > pd.Timestamp(end):
    start, end = end, start

k = services.kpis(df, start, end)
# next-7-day forecast for the KPI card
try:
    fc = services.forecast(df, horizon_days=7)
    forecast_7 = float(fc["future"].sum())
    prev7 = float(services.daily_totals(df, pd.Timestamp(start), pd.Timestamp(end)).tail(7).sum())
    forecast_delta = pct_change(forecast_7, prev7) if prev7 else None
except Exception:
    forecast_7 = 0.0
    forecast_delta = None

c = st.columns(4)
with c[0]:
    kpi("Total energy used", f"{k['total']:,.1f}", "kWh", pct_change(k['total'], k['prev_total']))
with c[1]:
    kpi("Estimated bill", f"Rs {k['bill']:,.0f}", "/ period", pct_change(k['bill'], k['prev_bill']))
with c[2]:
    kpi("Average daily usage", f"{k['avg_daily']:,.2f}", "kWh", pct_change(k['avg_daily'], k['prev_avg_daily']))
with c[3]:
    kpi("Forecast (next 7 days)", f"{forecast_7:,.1f}", "kWh", forecast_delta, lower_is_better=True,
        note="Based on selected model")

st.write("")
l, r = st.columns([2, 1])
with l.container(border=True):
    st.subheader("Energy Consumption Trend")
    daily = services.daily_totals(df, start, end)
    ps, pe = previous_period(start, end)
    prev_daily = services.daily_totals(df, ps, pe)
    if daily.empty:
        st.caption("No data for the selected period.")
    else:
        st.plotly_chart(charts.area_trend(daily, prev_daily), use_container_width=True)

with r.container(border=True):
    st.subheader("Appliance Breakdown")
    table = services.appliance_table(df, start, end)
    if table.empty:
        st.caption("No appliance data for the selected period.")
    else:
        st.plotly_chart(charts.donut(table["Appliance"], table["Energy (kWh)"], f"{k['total']:,.1f}<br>kWh total"), use_container_width=True)

a, b = st.columns(2)
with a.container(border=True):
    st.subheader("Recent Alerts")
    an = services.anomalies(df, start, end)
    if an is None or an.empty:
        st.caption("No unusual activity detected for the selected period.")
    else:
        for _, row in an.head(5).iterrows():
            d = pd.Timestamp(row["date"]).strftime("%d %b %Y")
            pct = f" &bull; {row['pct_above']:.0f}% above baseline" if row.get("pct_above", 0) else ""
            st.markdown(
                f"**{row['appliance']} usage spike** {badge(row['severity'])}<br>"
                f"<span class='ww-kpi-label'>{d} &bull; {row['energy_kwh']:.2f} kWh{pct}</span>",
                unsafe_allow_html=True,
            )
            st.write("")

with b.container(border=True):
    st.subheader("Saving Opportunity")
    recs = services.recommendations(df, start, end)
    if not recs:
        st.caption("Select a period with usage data to see suggestions.")
    else:
        r0 = recs[0]
        st.markdown(f"**{r0['title']}**")
        st.caption(r0["reason"])
        st.success(f"Potential saving ~ {r0['saving_kwh']:.1f} kWh (Rs {r0['saving_rs']:,.0f}) this period")

footer(f"{report.get('source','dataset')} &bull; {report.get('start','?')[:10]} to {report.get('end','?')[:10]}")
