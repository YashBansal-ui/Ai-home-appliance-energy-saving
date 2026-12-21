
import pandas as pd
import time
import sys
from pathlib import Path

START = time.time()

PROJECT_DIR = Path(__file__).resolve().parents[3]

sys.path.insert(0, str(PROJECT_DIR))
from Recommendation.project_paths import load_power_data

OUTPUT_FILE = Path(__file__).resolve().parent / "total_daily_anomalies.csv"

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

# Calculate total household energy per interval (kWh)
total_energy = df[appliances].sum(axis=1) * 0.5 / 1000

energy = pd.DataFrame({
    "Timestamp": df["Timestamp"],
    "Total_kWh": total_energy
})

# Aggregate into daily consumption
daily = energy.groupby("Timestamp")["Total_kWh"].sum().to_frame()

# Exclude zero-consumption days
active_data = daily.loc[
    daily["Total_kWh"] > 0, "Total_kWh"
].copy()

results = []

if len(active_data) >= 10:

    # Train Isolation Forest
    model = train_anomaly_model(active_data)

    # Detect anomalies
    detected = detect_anomalies(model, active_data)

    # Calculate averages using normal readings only
    normal_data = detected.loc[
        detected["Prediction"] == 1,
        "Actual_kWh"
    ]

    if not normal_data.empty:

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

            results.append(details)


# Save results
columns = [
    "Date", "Actual_kWh",
    "Reference_Average_kWh", "Reference_Type",
    "Excess_kWh", "Percentage_Higher",
    "Anomaly_Score", "Classification"
]

result_df = pd.DataFrame(results, columns=columns)

result_df.to_csv(OUTPUT_FILE, index=False)

print("\n========== TOTAL DAILY ANOMALY DETECTION ==========")
print("Total days analysed:", len(daily))
print("High anomalies detected:", len(result_df))

if not result_df.empty:

    print("\nDetected anomalies:")
    print(result_df.to_string(index=False))

print("\nExecution time:", round(time.time() - START, 2), "seconds")
