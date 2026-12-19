import streamlit as st
import pandas as pd
import core.chart as charts
from core.theme import footer, kpi
from core import services
from core.state import get_settings

st.markdown("<div class='ww-eyebrow'>Prediction</div>", unsafe_allow_html=True)
st.title("Energy Forecast")

df, report = services.get_data()
settings = get_settings()

c1, c2 = st.columns([1,1])
with c1:
    model_name = st.selectbox("Model", services.model_names(),
                              index=services.model_names().index(settings.get("forecast_model", "Sklearn Linear Regression"))
                              if settings.get("forecast_model") in services.model_names() else 0)
with c2:
    horizon = st.slider("Forecast horizon (days)", 3, 30, int(settings.get("forecast_horizon_days", 7)))

with st.spinner("Training model and generating forecast..."):
    result = services.forecast(df, horizon_days=horizon, model_name=model_name)

ev = result["eval"]
future = result["future"]

kc = st.columns(4)
with kc[0]: kpi("Model", model_name, "", note="Pluggable via ml/forecaster.py")
with kc[1]: kpi("MAE (holdout)", f"{ev['mae']:.2f}", "kWh", note="Lower is better", lower_is_better=True)
with kc[2]: kpi("RMSE (holdout)", f"{ev['rmse']:.2f}", "kWh", note="Lower is better", lower_is_better=True)
with kc[3]: kpi("R? (holdout)", f"{ev['r2']:.3f}", "", note="Closer to 1 is better", lower_is_better=False)

st.write("")
left, right = st.columns([2,1])
with left.container(border=True):
    st.subheader("Actual vs predicted (holdout)")
    eval_df = pd.DataFrame({"actual": ev["actual"], "predicted": ev["predicted"]})
    st.plotly_chart(charts.actual_vs_pred(eval_df), use_container_width=True)

with right.container(border=True):
    st.subheader(f"Next {horizon} days (predicted)")
    fut_df = future.reset_index()
    fut_df.columns = ["Date", "Predicted kWh"]
    fut_df["Predicted kWh"] = fut_df["Predicted kWh"].round(3)
    st.dataframe(fut_df, use_container_width=True, hide_index=True, height=300)
    st.caption(f"Total forecast: **{future.sum():.1f} kWh** (Rs {future.sum() * float(settings['tariff']):,.0f})")

with st.container(border=True):
    st.subheader("Recent daily usage (actual)")
    daily = result["daily"].tail(60)
    st.plotly_chart(charts.area_trend(daily, None), use_container_width=True)

st.info("To use your own model: implement `fit(y)`/`predict(horizon)` in `ml/forecaster.py` (see `MyModel`) or load a pickle there, then select it here. Pages do not need changes.")
footer(f"Forecast model: {model_name}")
