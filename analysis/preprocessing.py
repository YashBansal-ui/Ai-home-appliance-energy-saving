"""Turns the raw power_data.csv layout into the processed frame used everywhere in the website."""
import pandas as pd

#YEAR = 2025          # same year as prediction/Data_prepare.py

METADATA_COLUMNS = ["Reading_ID", "Month", "day", "hour", "minute", "Date",
                    "Anomaly_Flag", "Anomaly_Appliance","Year"]
DERIVED_COLUMNS = ["timestamp", "Total_Power_W", "Energy_kWh",
                   "Weekday", "Day_Type", "Season", "Statistical_Outlier"]


def preprocess_data(raw_df):
    """Returns (data, appliance_columns). Appliance columns are power in W per 30-min reading."""
    data = raw_df.copy()
    
    # The PC column has a very long header in the original file -> call it "PC"
    pc_columns = [c for c in data.columns if c.startswith("PC(")]
    if pc_columns:
        data = data.rename(columns={pc_columns[0]: "PC"})

    appliance_columns = get_appliance_columns(data)

    # Timestamp: hour is 1-24 and minute is a 0/1 flag (first / second half-hour)
    data["timestamp"] = pd.to_datetime({
        "year": data["Year"],
        "month": data["Month"],
        "day": data["Date"],
        "hour": data["hour"] - 1,
        "minute": data["minute"] * 30,
    })
    data = data.sort_values("timestamp").reset_index(drop=True)

    data["Total_Power_W"] = data[appliance_columns].sum(axis=1)
    data["Energy_kWh"] = data["Total_Power_W"] * 0.5 / 1000      # 30-minute readings
    return data, appliance_columns


def get_appliance_columns(data):
    excluded = METADATA_COLUMNS + DERIVED_COLUMNS
    return [c for c in data.columns if c not in excluded]
