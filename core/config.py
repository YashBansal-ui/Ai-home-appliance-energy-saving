"""
Project-wide constants. Edit here to change the dataset assumptions, appliance groups, colours or anomaly rules.
"""
import re
from pathlib import Path

from prediction.Data_prepare import DATA_FILE, YEAR       # one source of truth shared with your model scripts

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = DATA_FILE                 # prediction/DATASET/power_data.csv  (the MAIN data file)
DATASET_YEAR = YEAR                   # the file has no year column; set it in prediction/Data_prepare.py
CSS_DIR = ROOT / "css"
SETTINGS_FILE = ROOT / "settings.json"

# Columns of power_data.csv that are NOT appliances
META_COLS = ["Reading_ID", "Month", "day", "hour", "minute", "Date", "Anomaly_Flag", "Anomaly_Appliance"]

# ---------------------------------------------------------------- settings (only the tariff is editable in the UI)
DEFAULT_SETTINGS = {"tariff": 8.0}     # ₹ per kWh

# ---------------------------------------------------------------- anomaly rules (used by insights/anomaly.py)
ANOMALY_K = 3.5            # robust z-score threshold: higher = fewer, stronger anomalies
ANOMALY_MODERATE_X = 1.5   # severity Moderate if reading >= 1.5 x the appliance's typical active load
ANOMALY_HIGH_X = 2.5       # severity High if >= 2.5 x

# ---------------------------------------------------------------- grouping the 33 appliance columns for the dashboard
GROUP_RULES = [
    (r"^fan\b", "Fans"), (r"^light\b", "Lights"), (r"^ac$", "Air Conditioner"),
    (r"^wm$", "Washing Machine"), (r"^fridge$", "Refrigerator"), (r"^ge[a-z]*ser$|^geyser$", "Water Heater"),
    (r"^heater$", "Room Heater"), (r"^air fryer$", "Air Fryer"), (r"^water pur", "Water Purifier"),
    (r"^pc\b", "Gaming PC"), (r"^induction$", "Induction Cooktop"),
]


def group_of(col: str) -> str:
    c = str(col).strip().lower()
    for pattern, group in GROUP_RULES:
        if re.search(pattern, c):
            return group
    return str(col).strip()


def short_name(col: str) -> str:
    """The model files keep the very long PC column header; show it as 'PC'."""
    return "PC" if str(col).startswith("PC(") else str(col)


# ---------------------------------------------------------------- colours for the Plotly charts
PALETTE = {"navy": "#0B2545", "teal": "#14B8A6", "grey": "#B8C4D6", "warn": "#F59E0B", "danger": "#EF4444"}
GROUP_COLORS = {
    "Air Conditioner": "#0B2545", "Refrigerator": "#14B8A6", "Water Heater": "#F59E0B", "Room Heater": "#EF4444",
    "Washing Machine": "#6366F1", "Fans": "#38BDF8", "Lights": "#FACC15", "TV": "#EC4899",
    "Microwave": "#A78BFA", "Induction Cooktop": "#F97316", "Air Fryer": "#84CC16", "Motor": "#0EA5E9",
    "Mixer": "#D946EF", "Gaming PC": "#7C3AED", "Router": "#64748B", "Water Purifier": "#2DD4BF", "Others": "#94A3B8",
}
_FALLBACK = ["#0B2545", "#14B8A6", "#F59E0B", "#6366F1", "#38BDF8", "#EC4899", "#84CC16", "#F97316"]


def color_for(name: str) -> str:
    return GROUP_COLORS.get(name, _FALLBACK[sum(map(ord, str(name))) % len(_FALLBACK)])
