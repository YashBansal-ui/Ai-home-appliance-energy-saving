# Wattwise – AI Energy Saver (Streamlit starter)

Navy/teal dashboard matching your Figma design. Runs out of the box on generated sample data;
you plug in **your dataset** and **your ML models**.

## Run
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Pages (`views/`)
| Page | File | Uses |
|---|---|---|
| Overview | `overview.py` | KPIs, trend, breakdown, alerts, saving tip, next-day prediction |
| Energy Consumption | `consumption.py` | Daily/weekly/monthly bars vs previous period, hourly heatmap |
| Appliance Analytics | `appliances.py` | Usage, share, previous, cost per appliance, donut |
| Energy Forecast | `forecast.py` | MAE / RMSE / R², actual vs predicted, upcoming demand |
| AI Recommendations | `recommendations.py` | Priority + reason + estimated ₹ savings |
| Anomaly Detection | `anomalies.py` | Spikes with severity, filter |
| Reports | `reports.py` | CSV downloads: usage, cost, forecast |
| Settings | `settings.py` | Tariff, horizon, model choice, anomaly thresholds |
| Data Upload | `upload.py` | Drag-drop CSV, preview, column mapping, validation, processing |

## Where YOUR work goes
| Task | File | What to do |
|---|---|---|
| Forecast model | `ml/forecaster.py` | Implement `fit(y)` / `predict(horizon)` in `MyModel`, add it to `MODELS`. Pick it in Settings. |
| Features | `ml/features.py` | `make_features()` gives lags, rolling means, calendar and hour features |
| Metrics / validation | `ml/evaluate.py` | Walk-forward MAE/RMSE/R². Refit every k steps if your model is slow |
| Anomaly detection | `ml/anomaly.py` | Replace rolling-median rule (IsolationForest, z-score, ...). Keep the output columns |
| Recommendations | `ml/recommender.py` | Rule-based now; replace with ML if you like |

`core/services.py` is the only glue between pages and `ml/`, so pages never need editing when models change.

## Your data
See `DATA_SCHEMA.md`. Upload via the **Data Upload** page, or overwrite `data/sample_energy.csv`
to make it the permanent default. Everything is normalised to one canonical DataFrame
(DatetimeIndex, one kWh column per appliance, plus `Total`) by `core/data_loader.py`.

## Notes
* No live meters/IoT: the footer says "Not connected to a live meter", like the design.
* Settings and uploaded data live in `st.session_state` (per browser session).
* Tariff default is ₹8/kWh; change it in Settings.
