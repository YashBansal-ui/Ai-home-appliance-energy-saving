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
  config.py             appliance groups, colours, anomaly thresholds, file paths
  data.py               loads power_data.csv + upload validation
  forecasts.py          reads your output.pkl files
  charts.py             Plotly charts          render.py  Lab output viewer
  metrics.py, state.py, services.py, settings.py, theme.py, registry.py

analysis/               YOUR Final_Analysis modules (+ the fixes listed below)
prediction/             YOUR Pridiction folder – models, Data_prepare.py, Prediction.py
  DATASET/power_data.csv   <- the MAIN data file (website and models both read it)
insights/               anomaly detector + recommendation rules (rule based, easy to edit)
my_functions/           drop your own analysis functions here (appear in the Analysis Lab)
```

## How the update works
1. **Data Upload page → section 2**: upload a new file (validated, old file backed up to `prediction/DATASET/backup/`),
   or just replace `prediction/DATASET/power_data.csv` yourself.
2. **Section 3 → Update predictions**: runs your four model scripts one after another (each retrains and rewrites its
   `output.pkl`). Tick the steps you want. The hourly appliance models take the longest (~3 min on a normal PC).
3. The sidebar and Forecast page warn when the data file is newer than the predictions. Charts and tables refresh by themselves.

Terminal alternative: `python update_pipeline.py`

## Pages and the code behind them
| Page | Uses |
|---|---|
| Overview / Consumption | `core/metrics.py` + hourly kWh built in `core/data.py`; next-day KPI from your daily model |
| Appliance Analytics | `analysis/consumption.py`, `analysis/patterns.py` |
| Energy Forecast | your 4 `output.pkl` files: MAE/RMSE/R², actual vs predicted, next 7 d / 24 h / 3 d / 72 h, model comparison |
| Anomaly Detection | `insights/anomaly.py` (robust z-score). Uses labels too if the file has `Anomaly_Flag` columns |
| Charts | `analysis/visualizations.py`, `analysis/appliance_visualizations.py` (PNG download on every chart) |
| Analysis Lab | every function in `analysis/` and `my_functions/` whose first parameter is `data` |
| Settings | tariff only (₹/kWh) |

## Changes made to your code
* `prediction/Data_prepare.py`: `Anomaly_Flag` / `Anomaly_Appliance` are now treated as metadata. Before, a file containing them would crash (they were read as appliances).
* `analysis/time_analysis.py`: **weekday vs weekend now uses the dataset's `day` column** (6, 7 = weekend). The calendar version said weekend 29.8 < weekday 32.0 kWh; by the data's own weekday column it is weekend 35.9 > weekday 29.6. (Jan 1 is `day`=1 in the file but a Wednesday in 2025.)
* `analysis/appliance_visualizations.py`: comparison chart plotted kWh but was titled "Average Power (W)" – fixed; `create_appliance_comparison_table` sorted by a column that did not exist – fixed.
* `analysis/visualizations.py`: every chart now returns its figure (no `plt.show()`, no forced save), so it can be drawn in the website; titles use the year of the data instead of a fixed "2025".
* `analysis/data_quality.py`, `anomalies.py`: no longer fail when the file has no anomaly columns; expected readings are computed from the data.
* `analysis/run_analysis.py`: now reads `power_data.csv` and is the optional "Export analysis files" step.

Left out of the zip: the `Test` folders and the two test CSVs (`power_data_2025_2026.csv`, `power_data_2025_2029.csv`).
