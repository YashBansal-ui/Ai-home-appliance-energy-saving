"""Wattwise - AI Energy Saver

A Streamlit dashboard that visualises home appliance energy usage, forecasts demand,
detects anomalies and suggests savings. Styling lives only in core/theme.py.

Run:
  pip install -r requirements.txt
  streamlit run app.py

Folders:
  views/     Streamlit pages (UI only; call core/services.py)
  core/      config, theme (CSS), state, data_loader, services (glue)
  analysis/  data aggregation / KPI logic (edit here to change analytics)
  ml/        pluggable models: forecaster, features, evaluate, anomaly, recommender

Plug in YOUR model:
  - Forecast: implement fit(y)/predict(horizon) in ml/forecaster.py (see MyModel),
    or load your pickle there, and add it to MODELS. Select it in Settings/Forecast.
  - Anomaly: add a detector function in ml/anomaly.py returning the standard columns
    (date, appliance, energy_kwh, expected_kwh, pct_above, severity) and register it in DETECTORS.
  - Recommendations: replace logic in ml/recommender.py.

Dataset:
  Bundled default: data/home_power_usage_synthetic_2025.xlsx (30-min readings for 2025).
  Upload CSV/XLSX from the Data Upload page; core/data_loader.py normalises everything
  to: DatetimeIndex + one kWh column per appliance + Total (+ optional anomaly columns).

Notes:
  - Tariff default is Rs 8/kWh; change it in Settings.
  - Settings/uploads are per-browser-session (st.session_state).
  - No live meter connection.
