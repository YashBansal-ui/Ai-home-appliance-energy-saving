
import sys
import time
from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[3]

sys.path.insert(0, str(PROJECT_DIR))
from Recommendation.project_paths import load_power_data, short_name, PREDICTION_DIR
OUTPUT_FILE = Path(__file__).resolve().parent / "predicted_appliance_daily_anomalies.csv"

sys.path.insert(0, str(PREDICTION_DIR))
from Prediction import get_daily_appliances

sys.path.insert(0, str(PROJECT_DIR / "Recommendation" / "anomly_detection"))
from Anomly_finalizer import (
    train_anomaly_model,
    detect_anomalies,
    calculate_reference,
    calculate_anomaly_details
)

start_time = time.time()

print("\n========== PREDICTED DAILY APPLIANCE ANOMALY DETECTION ==========")

df, appliances = load_power_data()        # Timestamp added, PC renamed, label columns ignored

predictions = {short_name(k): v for k, v in get_daily_appliances().items()}

all_anomalies = []
skipped = []

for appliance in appliances:

    if appliance not in predictions:
        skipped.append(appliance)
        continue

    historical_data = df[["Timestamp", appliance]].copy()

    historical_data["Energy_kWh"] = (
        historical_data[appliance] * 0.5 / 1000
    )

    daily_data = historical_data.groupby("Timestamp")["Energy_kWh"].sum()
    daily_data = daily_data[daily_data > 0]

    if len(daily_data) < 10:
        skipped.append(appliance)
        continue

    appliance_predictions = predictions[appliance]

    if appliance_predictions.empty:
        continue

    prediction_column = appliance_predictions.columns[0]
    predicted_values = appliance_predictions[prediction_column]

    model = train_anomaly_model(daily_data)

    historical_results = detect_anomalies(model, daily_data)

    normal_data = historical_results.loc[
        historical_results["Prediction"] == 1,
        "Actual_kWh"
    ]

    if normal_data.empty:
        skipped.append(appliance)
        continue

    predicted_results = detect_anomalies(model, predicted_values)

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
                details["Appliance"] = appliance
                all_anomalies.append(details)

columns = [
    "Date",
    "Appliance",
    "Actual_kWh",
    "Reference_Average_kWh",
    "Reference_Type",
    "Excess_kWh",
    "Percentage_Higher",
    "Anomaly_Score",
    "Classification"
]

result = pd.DataFrame(all_anomalies, columns=columns)

if not result.empty:
    result = result[columns]
    result = result.sort_values(["Date", "Appliance"])

result.to_csv(OUTPUT_FILE, index=False)

print("\nTotal appliances:", len(appliances))
print("Appliances analysed:", len(appliances) - len(skipped))
print("Appliances skipped:", len(skipped))
print("Predicted days per appliance: 3")
print("Total predicted appliance values:", len(predictions) * 3)
print("Predicted anomalies detected:", len(result))

if not result.empty:
    print("\nDetected anomalies:")
    print(result.to_string(index=False))
else:
    print("\nNo high anomalies detected.")

if skipped:
    print("\nSkipped appliances:", skipped)

print("\nOutput saved:", OUTPUT_FILE)
print(f"\nExecution time: {time.time() - start_time:.2f} seconds")
