# Recommendation Module

### 1. `\get_historical_anomaly_table()
Returns a list of formatted strings describing detected historical household and appliance anomalies.

### 2. get_predicted_anomaly_table()
Returns a list of formatted strings describing detected predicted household and appliance anomalies.

### 3. `get_historical_recommendations()
Returns a list of recommendations based on historical anomalies, including general energy-saving tips.

### 4. `get_predicted_recommendations()
Returns a list of recommendations based on predicted anomalies, including general energy-saving tips.


These are the functions you need to import
Currently our prediction anomalies are zero so their recommendation will be just empty

---------------------------------------------------------------
Website integration notes
- Keep this folder at the project root (next to prediction/). Its path is read by recommend/priority.py etc.
- The 4 scripts in anomly_detection/ are run by the Update button (see update_pipeline.py).
- Structured versions for the website: get_historical_recommendation_items(), get_predicted_recommendation_items().
- project_paths.py holds the data-file path, the year and the PC-name shortening used by the scripts.
