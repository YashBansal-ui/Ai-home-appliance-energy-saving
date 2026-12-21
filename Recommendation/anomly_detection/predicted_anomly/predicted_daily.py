
import sys
import time
from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[3]

sys.path.insert(0, str(PROJECT_DIR))
from Recommendation.project_paths import load_power_data, PREDICTION_DIR
OUTPUT_FILE = Path(__file__).resolve().parent / "predicted_total_daily_anomalies.csv"

sys.path.insert(0, str(PREDICTION_DIR))

from Prediction import get_daily_household

sys.path.insert(0, str(PROJECT_DIR / "Recommendation" / "anomly_detection"))

from Anomly_finalizer import (
    train_anomaly_model,
    detect_anomalies,
    calculate_reference,
    calculate_anomaly_details
)

start_time = time.time()

print("\n========== PREDICTED DAILY HOUSEHOLD ANOMALY DETECTION ==========")

df, appliances = load_power_data()        # Timestamp added, PC renamed, label columns ignored

df["Total_kWh"] = df[appliances].sum(axis=1) * 0.5 / 1000

daily_data = df.groupby("Timestamp")["Total_kWh"].sum()
daily_data = daily_data[daily_data > 0]

model = train_anomaly_model(daily_data)

historical_results = detect_anomalies(model, daily_data)

normal_data = historical_results.loc[
    historical_results["Prediction"] == 1, "Actual_kWh"
]

predictions = get_daily_household()

predicted_results = detect_anomalies(model, predictions["Predicted_kWh"])

anomalies = []

for date, row in predicted_results.iterrows():

    if row["Prediction"] == -1:

        reference_average, reference_type = calculate_reference(
            normal_data,
            date
        )

        details = calculate_anomaly_details(
            date,
            row["Actual_kWh"],
            reference_average,
            reference_type,
            row["Anomaly_Score"]
        )

        if details:
            anomalies.append(details)

result = pd.DataFrame(anomalies)

if not result.empty:
    result.insert(1, "Classification", result.pop("Classification"))
    result.to_csv(OUTPUT_FILE, index=False)
else:
    result.to_csv(OUTPUT_FILE, index=False)

print("\nTotal predicted days:", len(predictions))
print("Predicted anomalies detected:", len(result))

if not result.empty:
    print("\nDetected anomalies:")
    print(result.to_string(index=False))
else:
    print("\nNo high anomalies detected.")

print("\nOutput saved:", OUTPUT_FILE)
print(f"\nExecution time: {time.time() - start_time:.2f} seconds")
