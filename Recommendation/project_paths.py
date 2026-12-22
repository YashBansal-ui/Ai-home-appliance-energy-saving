
"""
Paths and data loading shared by the four anomaly scripts.
Supports datasets with or without a Year column.
"""

import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from prediction.Data_prepare import DATA_FILE as INPUT_FILE

PREDICTION_DIR = ROOT / "prediction"

METADATA = [
    "Reading_ID", "Month", "day", "hour", "minute",
    "Date", "Year", "Anomaly_Flag", "Anomaly_Appliance"
]


def short_name(col):
    return "PC" if str(col).startswith("PC(") else str(col)


def load_power_data():

    df = pd.read_csv(INPUT_FILE)

    df = df.rename(columns={c: short_name(c) for c in df.columns})

    # Use 2025 if the Year column is absent
    if "Year" not in df.columns:
        df["Year"] = 2025
    else:
        df["Year"] = pd.to_numeric(df["Year"], errors="coerce")

        if df["Year"].isnull().any():
            raise ValueError("Missing or invalid Year values found.")

        if not (df["Year"] % 1 == 0).all():
            raise ValueError("Year values must be integers.")

        df["Year"] = df["Year"].astype(int)

    appliances = [c for c in df.columns if c not in METADATA]

    if not appliances:
        raise ValueError("No appliance columns found.")

    df["Timestamp"] = pd.to_datetime({
        "year": df["Year"],
        "month": df["Month"],
        "day": df["Date"]
    })

    return df, appliances
