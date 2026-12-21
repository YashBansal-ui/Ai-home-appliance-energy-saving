
import pandas as pd
import time
import sys
from pathlib import Path

START = time.time()

PROJECT_DIR = Path(__file__).resolve().parents[3]

sys.path.insert(0, str(PROJECT_DIR))
from Recommendation.project_paths import load_power_data

OUTPUT_FILE = Path(__file__).resolve().parent / "appliance_anomalies.csv"


sys.path.insert(
    0,
    str(PROJECT_DIR / "Recommendation" / "anomly_detection")
)

from Anomly_finalizer import (
    train_anomaly_model,
    detect_anomalies,
    calculate_reference,
    calculate_anomaly_details
)

MIN_MONTHLY_DAYS = 16

# Load dataset
df, appliances = load_power_data()        # Timestamp added, PC renamed, label columns ignored

# Convert 30-minute power readings into energy (kWh)
energy = df[appliances] * 0.5 / 1000

energy["Timestamp"] = df["Timestamp"]

# Aggregate into daily consumption
daily = energy.groupby("Timestamp")[appliances].sum()

results = []

# Analyse each appliance independently
for device in appliances:

    # Exclude zero-consumption days
    active_data = daily.loc[
        daily[device] > 0, [device]
    ].copy()

    if len(active_data) < 10:
        continue

    # Train Isolation Forest
    model = train_anomaly_model(active_data[device])

    # Detect anomalies
    detected = detect_anomalies(
        model,
        active_data[device]
    )

    # Calculate averages using normal readings only
    normal_data = detected.loc[
        detected["Prediction"] == 1,
        "Actual_kWh"
    ]

    if normal_data.empty:
        continue

    # Examine detected anomalies
    anomalies = detected[
        detected["Prediction"] == -1
    ]

    for date, row in anomalies.iterrows():

        actual = row["Actual_kWh"]

        # Select monthly or overall reference
        reference_average, reference_type = calculate_reference(
            normal_data,
            date,
            MIN_MONTHLY_DAYS
        )

        # Calculate anomaly details
        details = calculate_anomaly_details(
            date,
            actual,
            reference_average,
            reference_type,
            row["Anomaly_Score"]
        )

        if details is None:
            continue

        details["Appliance"] = device

        results.append(details)


# Save results
columns = [
    "Date", "Appliance", "Actual_kWh",
    "Reference_Average_kWh", "Reference_Type",
    "Excess_kWh", "Percentage_Higher",
    "Anomaly_Score", "Classification"
]

result_df = pd.DataFrame(results, columns=columns)

result_df.to_csv(OUTPUT_FILE, index=False)

print("\n========== APPLIANCE ANOMALY DETECTION ==========")
print("Total appliances:", len(appliances))
print("High anomalies detected:", len(result_df))

if not result_df.empty:

    print("\nAnomalies by appliance:")
    print(result_df["Appliance"].value_counts())

    print("\nDetected anomalies:")
    print(result_df.to_string(index=False))

print("\nExecution time:", round(time.time() - START, 2), "seconds")
