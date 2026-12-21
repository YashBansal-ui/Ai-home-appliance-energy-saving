# Wattwise – AI Energy Saver (Streamlit)

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Folder map – where to change what
```
app.py                  page list + sidebar            (add / reorder pages here)
update_pipeline.py      what the UPDATE button runs    (replace STEPS with your single module later)
settings.json           saved tariff (created on first save)

css/                    ALL styling – no CSS inside .py files
  base.css              theme colours (:root block), titles, page width
  sidebar.css           dark navigation
  components.css        KPI cards, hero banner, badges

views/                  one file per page
  overview, consumption, appliances, forecast, recommendations, anomalies,
  analysis_charts (your matplotlib charts), lab, reports, settings, upload

core/                   shared code (no pages here)
  recommendations.py    the bridge to your Recommendation module (the only file that imports it)
  config.py             appliance groups, colours, file paths
  data.py               loads power_data.csv + upload validation
  forecasts.py          reads your output.pkl files
  charts.py             Plotly charts          render.py  Lab output viewer
  metrics.py, state.py, settings.py, theme.py, registry.py

analysis/               YOUR Final_Analysis modules (+ the fixes listed below)
prediction/             YOUR Pridiction folder – models, Data_prepare.py, Prediction.py
  DATASET/power_data.csv   <- the MAIN data file (website and models both read it)
Recommendation/         YOUR recommendation module: anomaly detection (IsolationForest) -> rules -> recommendations
my_functions/           drop your own analysis functions here (appear in the Analysis Lab)
```

## How the update works
1. **Data Upload page → section 2**: upload a new file (validated, old file backed up to `prediction/DATASET/backup/`),
   or just replace `prediction/DATASET/power_data.csv` yourself.
2. **Section 3 → Update predictions**: runs these steps in order (edit the list in `update_pipeline.py`):
   four model scripts (each rewrites its `output.pkl`), then four anomaly scripts of your Recommendation module
   (each rewrites an anomaly CSV). The predicted-anomaly scripts read the model outputs, so they must run after the models.
   The hourly appliance models take the longest (~3 min); the four anomaly scripts take ~30 s together.
3. The sidebar and the Forecast / Anomaly / Recommendation pages warn when the data file is newer than the results.

Terminal alternative: `python update_pipeline.py`

## Recommendation module
```
Recommendation/
  project_paths.py            data file, year, prediction folder (shared by the 4 scripts)  <- added
  anomly_detection/           Anomly_finalizer.py (IsolationForest) + 4 scripts that write the CSVs
  anomly_prepare/             CSV -> readable sentences
  recommend/                  priority.py, rules/ (rules_historical, rules_future), Random_tips.py
  recomendation_Main.py       get_*_anomaly_table(), get_*_recommendations()  (+ get_*_recommendation_items(), added)
```
The website calls your functions through `core/recommendations.py`. Tips are random, so the page keeps them
fixed until you press "Show different tips". When there are no predicted anomalies the pages say so and show the tips.

## Pages and the code behind them
| Page | Uses |
|---|---|
| Overview / Consumption | `core/metrics.py` + hourly kWh built in `core/data.py`; next-day KPI from your daily model |
| Appliance Analytics | `analysis/consumption.py`, `analysis/patterns.py` |
| Energy Forecast | your 4 `output.pkl` files: MAE/RMSE/R², actual vs predicted, next 7 d / 24 h / 3 d / 72 h, model comparison |
| AI Recommendations | `Recommendation/` (past usage and predictions) |
| Anomaly Detection | `Recommendation/` anomaly CSVs: past (period filter) and predicted |
| Charts | `analysis/visualizations.py`, `analysis/appliance_visualizations.py` (PNG download on every chart; anomaly chart uses your module's data) |
| Analysis Lab | every function in `analysis/` and `my_functions/` whose first parameter is `data` |
| Settings | tariff only (₹/kWh) |

## Changes made to your code
**Recommendation module** (output of your original text functions is unchanged – verified identical):
* The 4 anomaly scripts used the folder names `pridiction` / `Pridiction` and the year 2025; they now take paths, year and data loading from `Recommendation/project_paths.py`, so they always use the same `power_data.csv` as the models.
* The long PC column name is shortened to `PC` in the anomaly files (so the Eco-Mode hint for "PC" works and messages stay readable).
* `recomendation_Main.py`: new `build_recommendations()` / `get_*_recommendation_items()` return structured items (type, priority, date, appliance, excess kWh) for the website; `generate_recommendations()` builds the same text as before from them.
* `historical_reco.py`, `predicto_reco.py`: removed a debug `print(anomly_data)` that dumped a table on every call.
* Not changed, but worth knowing: the seasonal rules look for the exact names `Fan` / `Geyser`, while the data has `Fan 2`…`Fan 8` / `Geaser`, so those two rules never fire (only AC and Heater do). Matching them would add ~14 warnings such as "Fan 2 abnormal during Monsoon", so I left your rules as they are.

**Removed because the module replaces it:** `insights/anomaly.py` (reading-level detector), `insights/recommender.py` (appliance-share tips with estimated savings), `core/services.py`, the anomaly thresholds in `core/config.py`.

**Earlier fixes (analysis / prediction):**
* `prediction/Data_prepare.py`: anomaly label columns are ignored instead of being read as appliances.
* `analysis/time_analysis.py`: weekday vs weekend uses the dataset's `day` column (6, 7 = weekend), not the calendar.
* `analysis/appliance_visualizations.py`: wrong chart title and a sort by a non-existent column fixed; all charts return their figure.

Left out of the zip: the `Test` folders and the two test CSVs.
