import streamlit as st
from core import forecasts
from core import recommendations as rc
from core.state import get_dataset, tariff
from core.theme import badge, footer, kpi, page_title

ds, rate = get_dataset(), tariff()
page_title("AI Recommendations", "Built by your Recommendation module from the anomalies in your usage and predictions.")

if rc.last_update() is None:
    st.warning("The anomaly files are missing. Open **Data Upload → Update predictions** to create them.")
elif rc.is_stale():
    st.warning("The data file is newer than the anomaly files. Open **Data Upload → Update predictions** to refresh them.")

st.session_state.setdefault("tip_seed", 0)


def show(kind: str):
    seed = st.session_state["tip_seed"]
    anoms, all_items = rc.anomalies(kind), rc.items(kind, seed)
    advice = [i for i in all_items if i["type"] in ("household", "appliance")]
    tips = [i for i in all_items if i["type"] == "tip"]
    warnings = [i for i in all_items if i["type"] == "warning"]

    extra = float(anoms["Excess_kWh"].sum()) if len(anoms) else 0.0
    c = st.columns(4)
    with c[0]: kpi("Anomalies found", f"{len(anoms)}", "", note="in the anomaly files")
    with c[1]: kpi("Recommendations", f"{len(advice)}", "", note="most important cases")
    with c[2]: kpi("Critical", f"{int((anoms['Priority'] == 'Critical').sum()) if len(anoms) else 0}", "", note="more than 100% above normal")
    with c[3]: kpi("Extra energy", f"₹{extra * rate:,.0f}", "", note=f"{extra:,.1f} kWh above normal")
    st.write("")

    for w in warnings:
        st.error(w["message"])

    if not advice:
        if kind == "predicted":
            future = forecasts.get("daily_household")
            when = ""
            if future is not None:
                idx = future["future_predictions"].index
                when = f" ({idx.min():%d %b} – {idx.max():%d %b %Y})"
            st.success(f"No unusual usage is predicted for the coming days{when}, so there is nothing to act on. "
                       "General energy-saving tips are shown below.")
        else:
            st.success("No unusual usage found in the past data. General energy-saving tips are shown below.")

    for item in advice:                                                   # household first, then appliances
        with st.container(border=True):
            left, right = st.columns([4, 1.3])
            who = "Household" if item["type"] == "household" else item["appliance"]
            left.markdown(f"**{who}** &nbsp; {badge(item['priority'])} &nbsp; <span class='ww-kpi-label'>{item['date']}</span>",
                          unsafe_allow_html=True)
            left.write(item["message"])
            if item["excess_kwh"] is not None:
                right.metric("Extra energy", f"₹{item['excess_kwh'] * rate:,.0f}", f"{item['excess_kwh']:.1f} kWh", delta_color="off")

    if tips:
        with st.container(border=True):
            st.subheader("Energy-saving tips")
            for t in tips:
                st.markdown(f"💡 {t['message']}")
            if st.button("🔀 Show different tips", key=f"tips_{kind}"):
                st.session_state["tip_seed"] += 1
                st.rerun()
    st.caption("Only the most important cases become recommendations (see Recommendation/recomendation_Main.py for the limits). "
               "The complete list is on the Anomaly Detection page.")


tab_hist, tab_pred = st.tabs(["Based on past usage", "Based on predictions"])
with tab_hist:
    show("historical")
with tab_pred:
    show("predicted")
footer(ds.name)
