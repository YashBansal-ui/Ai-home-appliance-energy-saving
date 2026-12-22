import pandas as pd
import streamlit as st
from core import charts, forecasts
from core.state import get_dataset, tariff
from core.theme import footer, kpi, page_title

ds, rate = get_dataset(), tariff()
page_title("Energy Forecast", "Predictions from your trained models (output.pkl files). Refresh them on the Data Upload page.")

if forecasts.last_update() is None:
    st.warning("Some prediction files are missing. Open **Data Upload → Update models** to create them.")
elif forecasts.is_stale():
    st.warning("The data file is newer than the predictions. Open **Data Upload → Update models** to refresh them.")
else:
    st.caption(f"Predictions last updated {forecasts.last_update():%d %b %Y, %H:%M}.")

WINDOWS = {"Last 3 days": 3, "Last 7 days": 7, "Last 14 days": 14, "All": None}


def last_days(df, label):
    n = WINDOWS[label]
    return df if n is None else df[df.index > df.index.max() - pd.Timedelta(days=n)]


def metric_cards(m, cost_note, cost_value):
    c = st.columns(4)
    with c[0]: kpi("MAE", f"{m['MAE']:.3f}", "kWh", note="Mean absolute error")
    with c[1]: kpi("RMSE", f"{m['RMSE']:.3f}", "kWh", note="Root mean square error")
    with c[2]: kpi("R²", f"{m['R2']:.2f}", "", note="Coefficient of determination")
    with c[3]: kpi("Predicted cost", f"₹{cost_value:,.0f}", "", note=cost_note)


tab_house, tab_app = st.tabs(["Household", "Appliances"])

# =========================================================== household
with tab_house:
    mode = st.radio("Resolution", ["Daily (next 7 days)", "Hourly (next 24 hours)"], horizontal=True, key="fh_mode")
    hourly = mode.startswith("Hourly")
    out = forecasts.get("hourly_household" if hourly else "daily_household")
    if out is None:
        st.info("No output file for this model yet.")
    else:
        fut, test, metrics_all = out["future_predictions"], out["test_predictions"], out["metrics"]
# Predicted cost card
        col1, col2, col3, col4 = st.columns([1, 1, 1, 1])
        with col1:
            kpi(
                "Predicted cost",
                f"₹{fut['Ensemble'].sum() * rate:,.0f}",
                "",
                note="next 24 h" if hourly else "next 7 days"
            )

# IMPORTANT: The following sections must NOT be indented
# inside with c4.
    st.write("")

    with st.container(border=True):
                st.subheader("Upcoming Energy Demand")
                st.plotly_chart(charts.future_chart(fut), width="stretch")
                table = fut[["Ensemble"]].rename(columns={"Ensemble": "Predicted (kWh)"})
                table["Est. cost (₹)"] = table["Predicted (kWh)"] * rate
                st.dataframe(table.round(2), width="stretch")

    with st.container(border=True):
            st.subheader("Actual vs. Predicted")
            st.caption(f"Held-out test period ({test.index.min():%d %b} – {test.index.max():%d %b %Y}).")
            c1, c2 = st.columns(2)
            models = c1.multiselect("Models", [c for c in test.columns if c != "Actual"], default=["Ensemble"], key="fh_models")
            window = c2.selectbox("Window", list(WINDOWS), index=1 if hourly else 3, key="fh_window")
            if models:
                st.plotly_chart(charts.actual_vs_pred(last_days(test, window), models, main="Ensemble"), width="stretch")

    
    # Model performance metrics at the bottom
    st.write("")
    c1, c2, c3 = st.columns(3)

    m = metrics_all["Ensemble"]

    with c1:
            kpi("MAE", f"{m['MAE']:.3f}", "kWh",
                note="Mean absolute error")

    with c2:
            kpi("RMSE", f"{m['RMSE']:.3f}", "kWh",
                note="Root mean square error")

    with c3:
            kpi("R²", f"{m['R2']:.2f}", "",
                note="Coefficient of determination")

       
# =========================================================== appliances
with tab_app:
    mode = st.radio("Resolution", ["Daily (next 3 days)", "Hourly (next 72 hours)"], horizontal=True, key="fa_mode")
    hourly = mode.startswith("Hourly")
    out = forecasts.get("hourly_appliances" if hourly else "daily_appliances")
    if out is None:
        st.info("No output file for this model yet.")
    else:
        fut_all, test_all, met_all = out["future_predictions"], out["test_predictions"], out["metrics"]
        first = next(iter(fut_all.values()))
        col = "Ensemble" if "Ensemble" in first.columns else "Linear Regression"       # daily appliance models: LR only

        summary = pd.DataFrame([{"Appliance": a, "Predicted (kWh)": float(df[col].sum()),
                                 "Est. cost (₹)": float(df[col].sum()) * rate,
                                 "R² (test)": met_all[a][col]["R2"]} for a, df in fut_all.items()]
                               ).sort_values("Predicted (kWh)", ascending=False)

        with st.container(border=True):
            st.subheader("Predicted usage by appliance")
            st.caption(f"Total predicted energy over the next {'72 hours' if hourly else '3 days'} ({col}).")
            st.plotly_chart(charts.hbar(summary["Appliance"].head(15), summary["Predicted (kWh)"].head(15), h=420), width="stretch")
            st.dataframe(summary.round(3), hide_index=True, width="stretch",
                         column_config={"R² (test)": st.column_config.NumberColumn(format="%.2f")})

        st.subheader("One appliance in detail")
        app = st.selectbox("Appliance", summary["Appliance"].tolist(), key="fa_app")
        m = met_all[app][col]
        metric_cards(m, f"{app}, {'72 h' if hourly else '3 days'}", fut_all[app][col].sum() * rate)
        st.write("")
        c1, c2 = st.columns(2)
        with c1.container(border=True):
            st.markdown("**Actual vs. Predicted (test period)**")
            window = st.selectbox("Window", list(WINDOWS), index=1 if hourly else 3, key="fa_window")
            st.plotly_chart(charts.actual_vs_pred(last_days(test_all[app], window), [col], main=col, h=300), width="stretch")
        with c2.container(border=True):
            st.markdown("**Upcoming**")
            st.plotly_chart(charts.future_chart(fut_all[app], main=col, h=300), width="stretch")
        with st.expander("Metrics of every model for this appliance"):
            st.dataframe(pd.DataFrame(met_all[app]).T.astype(float).round(3), width="stretch")
footer(ds.name)
