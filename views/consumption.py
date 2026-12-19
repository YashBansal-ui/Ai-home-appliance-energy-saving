import streamlit as st
import pandas as pd
import core.chart as charts
from core.theme import footer, kpi
from core import services
from analysis.metrics import pct_change, previous_period

st.markdown("<div class='ww-eyebrow'>Usage</div>", unsafe_allow_html=True)
st.title("Energy Consumption")

df, report = services.get_data()
min_d, max_d = services.get_date_bounds(df)

c1, c2, c3 = st.columns([1,1,1])
with c1:
    start = st.date_input("From", value=max((max_d - pd.Timedelta(days=29)).date(), min_d.date()),
                          min_value=min_d.date(), max_value=max_d.date(), key="c_start")
with c2:
    end = st.date_input("To", value=max_d.date(), min_value=min_d.date(), max_value=max_d.date(), key="c_end")
with c3:
    grain = st.selectbox("View", ["Daily", "Weekly", "Monthly"], index=0)
if pd.Timestamp(start) > pd.Timestamp(end):
    start, end = end, start

k = services.kpis(df, start, end)
ps, pe = previous_period(start, end)
kc = st.columns(4)
with kc[0]: kpi("Total consumption", f"{k['total']:,.1f}", "kWh", pct_change(k['total'], k['prev_total']))
with kc[1]: kpi("Average daily", f"{k['avg_daily']:,.2f}", "kWh", pct_change(k['avg_daily'], k['prev_avg_daily']))
with kc[2]: kpi("Peak day", k['peak_day'], f"{k['peak_val']:.1f} kWh", note="Highest daily total")
with kc[3]: kpi("Top appliance", k['top_appliance'], "", note="Largest share this period")

st.write("")
left, right = st.columns([2,1])
with left.container(border=True):
    st.subheader(f"{grain} consumption (vs previous period)")
    if grain == "Daily":
        cur = services.daily_totals(df, start, end)
        prev = services.daily_totals(df, ps, pe)
    elif grain == "Weekly":
        cur = services.weekly_totals(df, start, end)
        prev = services.weekly_totals(df, ps, pe)
    else:
        cur = services.monthly_totals(df, start, end)
        prev = services.monthly_totals(df, ps, pe)
    if cur.empty:
        st.caption("No data for the selected period.")
    else:
        st.plotly_chart(charts.bar_compare(cur, prev), use_container_width=True)

with right.container(border=True):
    st.subheader("Share by appliance")
    table = services.appliance_table(df, start, end)
    if table.empty:
        st.caption("No appliance data.")
    else:
        st.plotly_chart(charts.donut(table["Appliance"], table["Energy (kWh)"], f"{k['total']:,.1f}<br>kWh"), use_container_width=True)

with st.container(border=True):
    st.subheader("Hourly usage pattern (average kWh)")
    hm = services.hourly_heatmap(df, start, end)
    if hm.empty:
        st.caption("Not enough data to build the heatmap.")
    else:
        st.plotly_chart(charts.heatmap(hm), use_container_width=True)

footer(f"{report.get('source','dataset')} &bull; {len(df):,} readings")
