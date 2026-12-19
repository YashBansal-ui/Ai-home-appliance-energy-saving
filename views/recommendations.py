import streamlit as st
import pandas as pd
from core.theme import badge, footer, kpi
from core import services
from analysis.metrics import pct_change

st.markdown("<div class='ww-eyebrow'>AI guidance</div>", unsafe_allow_html=True)
st.title("AI Recommendations")

df, report = services.get_data()
min_d, max_d = services.get_date_bounds(df)

c1, c2 = st.columns([1,1])
with c1:
    start = st.date_input("From", value=max((max_d - pd.Timedelta(days=29)).date(), min_d.date()),
                          min_value=min_d.date(), max_value=max_d.date(), key="r_start")
with c2:
    end = st.date_input("To", value=max_d.date(), min_value=min_d.date(), max_value=max_d.date(), key="r_end")
if pd.Timestamp(start) > pd.Timestamp(end):
    start, end = end, start

recs = services.recommendations(df, start, end)
k = services.kpis(df, start, end)

if not recs:
    st.info("No recommendations available for the selected period (not enough usage data).")
else:
    total_save_kwh = sum(r["saving_kwh"] for r in recs)
    total_save_rs = sum(r["saving_rs"] for r in recs)
    c = st.columns(3)
    with c[0]: kpi("Potential savings", f"{total_save_kwh:,.1f}", "kWh", note="Estimated for this period", lower_is_better=False)
    with c[1]: kpi("Estimated value", f"Rs {total_save_rs:,.0f}", "", note="At your tariff", lower_is_better=False)
    with c[2]: kpi("Recommendations", str(len(recs)), "", note="Prioritized by impact")

    st.write("")
    for r in recs:
        with st.container(border=True):
            top = st.columns([6,1,1.5,1.5])
            with top[0]:
                st.markdown(f"**{r['rank']}. {r['title']}** {badge(r['priority'])}", unsafe_allow_html=True)
                st.caption(r["reason"])
            with top[1]:
                st.metric("Save (kWh)", f"{r['saving_kwh']:.1f}")
            with top[2]:
                st.metric("Save (Rs)", f"{r['saving_rs']:,.0f}")
            with top[3]:
                pct = (r['saving_kwh'] / k['total'] * 100) if k['total'] else 0
                st.metric("% of usage", f"{pct:.1f}%")

st.info("Recommendations are generated in `ml/recommender.py`. Replace the logic there to use your own model/rules; the page will pick it up automatically.")
footer(f"{report.get('source','dataset')}")
