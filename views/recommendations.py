
import pandas as pd
import streamlit as st
from core import forecasts
from core import recommendations as rc
from core.state import get_dataset, tariff
from core.theme import badge, footer, kpi, page_title

ds, rate = get_dataset(), tariff()

page_title(
    "AI Recommendations",
    "Built by your Recommendation module from the anomalies in your usage and predictions."
)

if rc.last_update() is None:
    st.warning(
        "The anomaly files are missing. Open **Data Upload → Update predictions** to create them."
    )
elif rc.is_stale():
    st.warning(
        "The data file is newer than the predictions / anomalies. "
        "Open **Data Upload → Update predictions** to refresh them."
    )

st.session_state.setdefault("tip_seed", 0)


# ---------- DISPLAY SETTINGS ----------

MAX_RECOMMENDATIONS = 8
MAX_HIGH_PRIORITY_DISPLAY = 4
MAX_NORMAL_PRIORITY_DISPLAY = 3
MAX_HIGH_PRIORITY_WARNING = 15


# ---------- RECOMMENDATION SELECTION ----------

def select_recommendations(candidates):

    household = [
        item for item in candidates
        if item["type"] == "household"
    ]

    appliances = [
        item for item in candidates
        if item["type"] == "appliance"
    ]

    household.sort(
        key=lambda item: item["percentage"],
        reverse=True
    )

    appliances.sort(
        key=lambda item: item["percentage"],
        reverse=True
    )

    # Select the highest household recommendation
    selected_household = household[:1]

    remaining_slots = MAX_RECOMMENDATIONS - len(selected_household)

    # Separate appliance recommendations by priority
    high_priority = [
        item for item in appliances
        if item["percentage"] > 70
    ]

    normal_priority = [
        item for item in appliances
        if item["percentage"] <= 70
    ]

    # Select recommendations from both groups
    selected_high = high_priority[:MAX_HIGH_PRIORITY_DISPLAY]

    selected_normal = normal_priority[:MAX_NORMAL_PRIORITY_DISPLAY]

    selected_appliances = selected_high + selected_normal

    # Fill any remaining slots with unused recommendations
    if len(selected_appliances) < remaining_slots:

        selected_ids = {id(item) for item in selected_appliances}

        remaining = [
            item for item in appliances
            if id(item) not in selected_ids
        ]

        remaining.sort(
            key=lambda item: item["percentage"],
            reverse=True
        )

        selected_appliances.extend(
            remaining[:remaining_slots - len(selected_appliances)]
        )

    selected_appliances = selected_appliances[:remaining_slots]

    return selected_household + selected_appliances


# ---------- MAIN DISPLAY FUNCTION ----------

def show(kind: str, selected_period=None):

    seed = st.session_state["tip_seed"]

    anoms = rc.anomalies(kind).copy()
    all_items = rc.items(kind, seed)

    # ---------- CALENDAR FILTERING ----------

    if selected_period is not None:

        start_date, end_date = selected_period

        anoms["Date"] = pd.to_datetime(anoms["Date"])

        anoms = anoms[
            anoms["Date"].dt.date.between(start_date, end_date)
        ]

        filtered_items = []

        for item in all_items:

            if item["type"] in ("household", "appliance"):

                item_date = pd.to_datetime(
                    item["date"],
                    errors="coerce"
                )

                if (
                    pd.notna(item_date)
                    and start_date <= item_date.date() <= end_date
                ):
                    filtered_items.append(item)

            else:
                filtered_items.append(item)

        all_items = filtered_items

    # ---------- SEPARATE ITEM TYPES ----------

    advice_candidates = [
        item for item in all_items
        if item["type"] in ("household", "appliance")
    ]

    tips = [
        item for item in all_items
        if item["type"] == "tip"
    ]

    # ---------- SELECT DISPLAY RECOMMENDATIONS ----------

    advice = select_recommendations(advice_candidates)

    # ---------- HIGH PRIORITY WARNING ----------

    high_priority_count = sum(
        1 for item in advice_candidates
        if (
            item["type"] == "appliance"
            and item["percentage"] > 70
        )
    )

    warnings = []

    if high_priority_count >= MAX_HIGH_PRIORITY_WARNING:

        warnings.append({
            "message": (
                "WARNING: The maximum limit of 15 high-priority anomalies "
                "has been reached. This indicates excessively high power "
                "usage and may point to a faulty electrical system. "
                "A thorough inspection of the electrical system is recommended."
            )
        })

    # ---------- KPI CALCULATIONS ----------

    extra = (
        float(anoms["Excess_kWh"].sum())
        if len(anoms) else 0.0
    )

    critical_count = (
        int((anoms["Priority"] == "Critical").sum())
        if len(anoms) else 0
    )

    c = st.columns(4)

    with c[0]:
        kpi(
            "Anomalies found",
            f"{len(anoms)}",
            "",
            note="in the selected period" if selected_period else "in the anomaly files"
        )

    with c[1]:
        kpi(
            "Recommendations",
            f"{len(advice)}",
            "",
            note="most important cases"
        )

    with c[2]:
        kpi(
            "Critical",
            f"{critical_count}",
            "",
            note="more than 100% above normal"
        )

    with c[3]:
        kpi(
            "Extra energy",
            f"₹{extra * rate:,.0f}",
            "",
            note=f"{extra:,.1f} kWh above normal"
        )

    st.write("")

    # ---------- WARNINGS ----------

    for warning in warnings:
        st.error(warning["message"])

    # ---------- NO RECOMMENDATIONS ----------

    if not advice:

        if kind == "predicted":

            future = forecasts.get("daily_household")
            when = ""

            if future is not None:

                idx = future["future_predictions"].index

                when = (
                    f" ({idx.min():%d %b} – "
                    f"{idx.max():%d %b %Y})"
                )

            st.success(
                f"No unusual usage is predicted for the coming days{when}, "
                "so there is nothing to act on. "
                "General energy-saving tips are shown below."
            )

        else:

            st.success(
                "No unusual usage found in the selected period. "
                "General energy-saving tips are shown below."
            )

    # ---------- DISPLAY RECOMMENDATIONS ----------

    for item in advice:

        with st.container(border=True):

            left, right = st.columns([4, 1.3])

            who = (
                "Household"
                if item["type"] == "household"
                else item["appliance"]
            )

            left.markdown(
                f"**{who}** &nbsp; {badge(item['priority'])} &nbsp; "
                f"<span class='ww-kpi-label'>{item['date']}</span>",
                unsafe_allow_html=True
            )

            left.write(item["message"])

            if item["excess_kwh"] is not None:

                right.metric(
                    "Extra energy",
                    f"₹{item['excess_kwh'] * rate:,.0f}",
                    f"{item['excess_kwh']:.1f} kWh",
                    delta_color="off"
                )

    # ---------- ENERGY-SAVING TIPS ----------

    if tips:

        with st.container(border=True):

            st.subheader("Energy-saving tips")

            for tip in tips:
                st.markdown(f"💡 {tip['message']}")

            if st.button(
                "🔀 Show different tips",
                key=f"tips_{kind}"
            ):
                st.session_state["tip_seed"] += 1
                st.rerun()

    st.caption(
        "Recommendations are selected from all valid candidates according "
        "to their priority and display limits. "
        "The complete anomaly list is available on the Anomaly Detection page."
    )


# ---------- TABS ----------

tab_hist, tab_pred = st.tabs(
    ["Based on past usage", "Based on predictions"]
)


# ---------- HISTORICAL RECOMMENDATIONS ----------

with tab_hist:

    historical = rc.anomalies("historical")

    if not historical.empty:

        historical_dates = pd.to_datetime(historical["Date"])

        min_date = historical_dates.min().date()
        max_date = historical_dates.max().date()

        selected_period = st.date_input(
            "Select recommendation period",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            key="recommendation_calendar"
        )

        if len(selected_period) == 2:
            show("historical", selected_period)
        else:
            st.info("Select both a start date and an end date.")

    else:
        show("historical")


# ---------- PREDICTED RECOMMENDATIONS ----------

with tab_pred:
    show("predicted")


footer(ds.name)
