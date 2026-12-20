import streamlit as st
from core.state import get_settings, update_settings
from core.theme import footer
from core import services

st.markdown("<div class='ww-eyebrow'>Configuration</div>", unsafe_allow_html=True)
st.title("Settings")

s = get_settings()

with st.container(border=True):
    st.subheader("Energy & billing")
    c1, c2 = st.columns(2)
    with c1:
        tariff = st.number_input("Tariff (Rs per kWh)", min_value=0.0, value=float(s["tariff"]), step=0.5)
    with c2:
        fixed = st.number_input("Fixed monthly charge (Rs)", min_value=0.0, value=float(s.get("fixed_charge", 0.0)), step=10.0)

with st.container(border=True):
    st.subheader("Forecast model")
    c1, c2 = st.columns(2)
    with c1:
        model_name = st.selectbox("Forecast model", services.model_names(),
                                  index=services.model_names().index(s.get("forecast_model","Daily Ensemble (project model)"))
                                  if s.get("forecast_model") in services.model_names() else 0)
        st.caption("Default uses the project's trained daily ensemble prediction model (loaded from `ml/models/daily_household.pkl`).")
    with c2:
        horizon = st.slider("Default forecast horizon (days)", 3, 30, int(s.get("forecast_horizon_days", 7)))

with st.container(border=True):
    st.subheader("Anomaly detection")
    c1, c2 = st.columns(2)
    with c1:
        detector = st.selectbox("Anomaly detector", services.detector_names(),
                                index=services.detector_names().index(s.get("anomaly_model","Sklearn Isolation Forest"))
                                if s.get("anomaly_model") in services.detector_names() else 0)
        window = st.number_input("Baseline window (days)", min_value=7, max_value=60, value=int(s.get("anomaly_window_days",14)))
    with c2:
        moderate = st.number_input("Moderate threshold (% above baseline)", min_value=5, max_value=500, value=int(s.get("anomaly_moderate_pct",30)))
        high = st.number_input("High threshold (% above baseline)", min_value=10, max_value=1000, value=int(s.get("anomaly_high_pct",100)))

if st.button("Save settings", type="primary"):
    update_settings(
        tariff=float(tariff),
        fixed_charge=float(fixed),
        forecast_model=model_name,
        forecast_horizon_days=int(horizon),
        anomaly_model=detector,
        anomaly_window_days=int(window),
        anomaly_moderate_pct=float(moderate),
        anomaly_high_pct=float(high),
    )
    st.success("Settings saved for this session.")

st.write("")
with st.container(border=True):
    st.subheader("Where to plug in your own model")
    st.markdown("""
- **Forecast model**: `ml/forecaster.py` — the default "Daily Ensemble (project model)" loads the saved prediction output from `ml/models/daily_household.pkl` (same model used by the prediction pipeline). You can also implement `fit(y)` / `predict(horizon)` in `MyModel` or load another pickle and register it in `MODELS`.
- **Anomaly model**: `ml/anomaly.py` — add a detector function returning the standard columns and register it in `DETECTORS`.
- **Recommendations**: `ml/recommender.py` — replace `recommend()` logic.
- **Data analysis**: `analysis/metrics.py` — aggregation/KPI logic used by all pages.
- **Data loading/mapping**: `core/data_loader.py` — normalises any CSV/XLSX into the canonical schema.
- **Glue (pages call this only)**: `core/services.py`.

Pages never import ML code directly; they go through `core/services.py`, so you can swap models without touching the UI.
""")

footer("Settings are stored per browser session (st.session_state).")
