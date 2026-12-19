import streamlit as st
import pandas as pd
from core.theme import footer, kpi
from core import services

st.markdown("<div class='ww-eyebrow'>Export</div>", unsafe_allow_html=True)
st.title("Reports")

df, report = services.get_data()
min_d, max_d = services.get_date_bounds(df)

c1, c2 = st.columns([1,1])
with c1:
    start = st.date_input("From", value=max((max_d - pd.Timedelta(days=29)).date(), min_d.date()),
                          min_value=min_d.date(), max_value=max_d.date(), key="rp_start")
with c2:
    end = st.date_input("To", value=max_d.date(), min_value=min_d.date(), max_value=max_d.date(), key="rp_end")
if pd.Timestamp(start) > pd.Timestamp(end):
    start, end = end, start

k = services.kpis(df, start, end)
table = services.appliance_table(df, start, end)
daily = services.daily_totals(df, start, end).rename("Total_kWh").reset_index()
daily.columns = ["Date", "Total_kWh"]
an = services.anomalies(df, start, end)
recs = services.recommendations(df, start, end)
fc = services.forecast(df)

c = st.columns(4)
with c[0]: kpi("Total energy", f"{k['total']:,.1f}", "kWh")
with c[1]: kpi("Estimated bill", f"Rs {k['bill']:,.0f}", "")
with c[2]: kpi("Appliances", str(len(table)), "")
with c[3]: kpi("Anomalies", str(len(an)), "")

st.write("")
st.subheader("Download")

d1, d2, d3 = st.columns(3)
with d1:
    st.download_button("Download daily usage (CSV)", daily.to_csv(index=False).encode("utf-8"),
                       file_name="daily_usage.csv", mime="text/csv", use_container_width=True)
with d2:
    st.download_button("Download appliance summary (CSV)", table.to_csv(index=False).encode("utf-8"),
                       file_name="appliance_summary.csv", mime="text/csv", use_container_width=True)
with d3:
    fut = fc["future"].rename("Predicted_kWh").reset_index()
    fut.columns = ["Date", "Predicted_kWh"]
    st.download_button("Download forecast (CSV)", fut.to_csv(index=False).encode("utf-8"),
                       file_name="forecast.csv", mime="text/csv", use_container_width=True)

d4, d5, _ = st.columns(3)
with d4:
    st.download_button("Download anomalies (CSV)", an.to_csv(index=False).encode("utf-8") if not an.empty else "no anomalies".encode(),
                       file_name="anomalies.csv", mime="text/csv", use_container_width=True)
with d5:
    rec_df = pd.DataFrame(recs)
    st.download_button("Download recommendations (CSV)", rec_df.to_csv(index=False).encode("utf-8") if not rec_df.empty else "no recommendations".encode(),
                       file_name="recommendations.csv", mime="text/csv", use_container_width=True)

with st.container(border=True):
    st.subheader("Appliance summary preview")
    st.dataframe(table, use_container_width=True, hide_index=True)
with st.container(border=True):
    st.subheader("Daily usage preview")
    st.dataframe(daily.tail(30), use_container_width=True, hide_index=True)

footer(f"{report.get('source','dataset')}")
