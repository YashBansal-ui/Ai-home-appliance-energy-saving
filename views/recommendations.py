import streamlit as st
from core import forecasts, metrics, services
from core.state import get_dataset, header, tariff
from core.theme import badge, footer

ds, rate = get_dataset(), tariff()
s, e, ps, pe = header("AI Recommendations", "Personalised saving suggestions based on your usage.", ds.hourly)

recs = services.recs(metrics.slice_period(ds.hourly, s, e), rate)
fc = forecasts.get("daily_household")
if fc is not None:
    week = float(fc["future_predictions"]["Ensemble"].sum())
    st.info(f"Your model predicts about **{week:,.0f} kWh (₹{week * rate:,.0f})** over the next 7 days.")
if not recs:
    st.info("No recommendations for this period.")
else:
    st.success(f"Following all suggestions could save about **₹{sum(r['saving_rs'] for r in recs):,.0f}** in a period like this one.")
for r in recs:
    with st.container(border=True):
        left, right = st.columns([4, 1.4])
        left.markdown(f"**{r['title']}** &nbsp; {badge(r['priority'])}", unsafe_allow_html=True)
        left.caption(f"{r['appliance']} — {r['reason']}")
        right.metric("Est. saving", f"₹{r['saving_rs']:,.0f}", f"{r['saving_kwh']:.1f} kWh", delta_color="off")
footer(ds.name)
