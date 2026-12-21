"""
Paths and data loading shared by the four anomaly scripts.
(Replaces the hard-coded 'pridiction' / 'Pridiction' folder names and the year 2025 in each script.)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]                 # project folder (contains prediction/ and Recommendation/)
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
from prediction.Data_prepare import DATA_FILE as INPUT_FILE, YEAR      # same data file + year as the models

PREDICTION_DIR = ROOT / "prediction"                       # contains Prediction.py (get_daily_household ...)

METADATA = ["Reading_ID", "Month", "day", "hour", "minute", "Date", "Anomaly_Flag", "Anomaly_Appliance"]


def short_name(col):
    """The data file has a very long header for the PC column - call it 'PC' everywhere."""
    return "PC" if str(col).startswith("PC(") else str(col)


def load_power_data():
    """Returns (df, appliances). df has a 'Timestamp' (date) column; PC column is renamed to 'PC'."""
    df = pd.read_csv(INPUT_FILE)
    df = df.rename(columns={c: short_name(c) for c in df.columns})
    appliances = [c for c in df.columns if c not in METADATA]
    df["Timestamp"] = pd.to_datetime({"year": YEAR, "month": df["Month"], "day": df["Date"]})
    return df, appliances
