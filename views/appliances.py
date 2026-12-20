import streamlit as st
from analysis.consumption import appliance_consumption_analysis, appliance_usage_frequency
from analysis.patterns import appliance_correlation_analysis, appliance_daily_patterns, appliance_hourly_patterns
from core import charts, metrics
from core.state import get_dataset, header, tariff
from core.theme import footer

ds, rate = get_dataset(), tariff()
df = ds.hourly
s, e, ps, pe = header("Appliance Analytics", "See where your energy goes, appliance by appliance.", df)
raw = metrics.slice_raw(ds.raw, s, e)
top = list(raw[ds.appliances].mean().sort_values(ascending=False).index)      # biggest average load first

tabs = st.tabs(["Comparison", "Load analysis", "Usage frequency", "Hourly pattern", "Daily pattern", "Correlation"])

with tabs[0]:                                    # grouped appliances (Fans, Lights, ...)
    t = metrics.appliance_table(df, s, e, ps, pe, rate)
    left, right = st.columns([2, 1])
    with left.container(border=True):
        st.subheader("Appliance Comparison")
        sort = st.selectbox("Sort", ["Highest usage", "Lowest usage", "Highest cost"], label_visibility="collapsed")
        key, asc = {"Highest usage": ("Energy (kWh)", False), "Lowest usage": ("Energy (kWh)", True),
                    "Highest cost": ("Est. cost (₹)", False)}[sort]
        st.dataframe(t.sort_values(key, ascending=asc), hide_index=True, width="stretch",
                     column_config={"Energy (kWh)": st.column_config.NumberColumn(format="%.1f"),
                                    "Share (%)": st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100),
                                    "Previous (kWh)": st.column_config.NumberColumn(format="%.1f"),
                                    "Est. cost (₹)": st.column_config.NumberColumn(format="₹%.0f")})
    with right.container(border=True):
        st.subheader("Energy Share")
        st.plotly_chart(charts.donut(t["Appliance"], t["Energy (kWh)"], f"{t['Energy (kWh)'].sum():,.1f}<br>kWh total", 340), width="stretch")
    with st.container(border=True):
        st.subheader("Contribution by appliance")
        tt = t.sort_values("Energy (kWh)", ascending=False)
        st.plotly_chart(charts.hbar(tt["Appliance"], tt["Energy (kWh)"], h=420), width="stretch")

with tabs[1]:                                    # individual appliances (your analysis/consumption.py)
    st.caption("`appliance_consumption_analysis` – load in W per 30-minute reading, energy in kWh.")
    res = appliance_consumption_analysis(raw, ds.appliances)
    res["Est_Cost_Rs"] = res["Total_Energy_kWh"] * rate
    st.dataframe(res.round(1), width="stretch")
    st.plotly_chart(charts.hbar(res.index[:15], res["Total_Energy_kWh"][:15], h=460), width="stretch")

with tabs[2]:
    st.caption("`appliance_usage_frequency` – share of readings in which each appliance draws power.")
    res = appliance_usage_frequency(raw, ds.appliances)
    st.dataframe(res.round(1), width="stretch")
    st.plotly_chart(charts.bar_series(res["Usage_Percentage"], ytitle="% of readings"), width="stretch")

with tabs[3]:
    sel = st.multiselect("Appliances", ds.appliances, default=top[:6], key="hp_sel")
    if sel:
        st.caption("`appliance_hourly_patterns` – mean power (W) by hour of day (1–24).")
        st.plotly_chart(charts.line_multi(appliance_hourly_patterns(raw, sel)), width="stretch")

with tabs[4]:
    sel = st.multiselect("Appliances", ds.appliances, default=top[:6], key="dp_sel")
    if sel:
        st.caption("`appliance_daily_patterns` – mean power (W) per day in the selected period.")
        st.plotly_chart(charts.line_multi(appliance_daily_patterns(raw, sel)), width="stretch")

with tabs[5]:
    n = st.slider("Number of appliances (top by average load)", 5, len(ds.appliances), min(15, len(ds.appliances)))
    st.caption("`appliance_correlation_analysis` – which appliances tend to run together.")
    st.plotly_chart(charts.heat(appliance_correlation_analysis(raw, top[:n]), diverging=True), width="stretch")
footer(ds.name)
