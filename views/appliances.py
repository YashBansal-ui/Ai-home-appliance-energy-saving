import streamlit as st
import pandas as pd
import core.chart as charts
from core.theme import footer, kpi
from core import services
from analysis.metrics import pct_change

st.markdown("<div class='ww-eyebrow'>Appliances</div>", unsafe_allow_html=True)
st.title("Appliance Analytics")

df, report = services.get_data()
min_d, max_d = services.get_date_bounds(df)

c1, c2 = st.columns([1,1])
with c1:
    start = st.date_input("From", value=max((max_d - pd.Timedelta(days=29)).date(), min_d.date()),
                          min_value=min_d.date(), max_value=max_d.date(), key="a_start")
with c2:
    end = st.date_input("To", value=max_d.date(), min_value=min_d.date(), max_value=max_d.date(), key="a_end")
if pd.Timestamp(start) > pd.Timestamp(end):
    start, end = end, start

table = services.appliance_table(df, start, end)
k = services.kpis(df, start, end)

if table.empty:
    st.info("No appliance data for the selected period.")
else:
    top = table.iloc[0]
    c = st.columns(4)
    with c[0]: kpi("Top appliance", top["Appliance"], "", note=f"{top['Share (%)']:.1f}% of total")
    with c[1]: kpi("Top appliance energy", f"{top['Energy (kWh)']:.1f}", "kWh", pct_change(top['Energy (kWh)'], top['Previous (kWh)']))
    with c[2]: kpi("Top appliance cost", f"Rs {top['Cost (INR)']:,.0f}", "", note="This period")
    with c[3]: kpi("Appliances tracked", str(len(table)), "", note="With usage > 0")

    st.write("")
    l, r = st.columns([2,1])
    with l.container(border=True):
        st.subheader("Energy by appliance (kWh)")
        st.plotly_chart(charts.hbar(table["Appliance"].tolist(), table["Energy (kWh)"].tolist(),
                                    h=max(300, 40*len(table))), use_container_width=True)
    with r.container(border=True):
        st.subheader("Share of total")
        st.plotly_chart(charts.donut(table["Appliance"], table["Energy (kWh)"], f"{k['total']:,.1f}<br>kWh"), use_container_width=True)

    with st.container(border=True):
        st.subheader("Appliance details")
        st.dataframe(
            table,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Energy (kWh)": st.column_config.NumberColumn(format="%.2f"),
                "Share (%)": st.column_config.NumberColumn(format="%.2f%%"),
                "Previous (kWh)": st.column_config.NumberColumn(format="%.2f"),
                "Change (%)": st.column_config.NumberColumn(format="%.2f%%"),
                "Cost (INR)": st.column_config.NumberColumn(format="Rs %.2f"),
            },
        )

footer(f"{report.get('source','dataset')}")
