import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "project_dataset.csv"      # default dataset loaded at start-up


# Columns: Reading_ID, Month, day (weekday 1=Mon..7=Sun), hour (1-24), minute (0/1 flag =
# first/second half-hour), Date (day of month), <appliance columns in WATTS>, Anomaly_Flag, Anomaly_Appliance
INTERVAL_MIN = 30          # minutes per reading
DATASET_YEAR = 2018        # the file has no year. 365 days with Jan 1 = Monday matches 2018 (or 2029).
META_COLS = ["Reading_ID", "Month", "day", "hour", "minute", "Date", "Anomaly_Flag", "Anomaly_Appliance", "Timestamp"]

# ---- grouping 33 appliance columns into dashboard categories -------------------------------
GROUP_RULES = [
    (r"^fan\b", "Fans"), (r"^light\b", "Lights"), (r"^ac$", "Air Conditioner"),
    (r"^wm$", "Washing Machine"), (r"^fridge$", "Refrigerator"), (r"^ge[a-z]*ser$|^geyser$", "Water Heater"),
    (r"^heater$", "Room Heater"), (r"^air fryer$", "Air Fryer"), (r"^water pur", "Water Purifier"), (r"^pc\b", "Gaming PC"),
    (r"^induction$", "Induction Cooktop"),
]


def group_of(col: str) -> str:
    c = str(col).strip().lower()
    for pat, g in GROUP_RULES:
        if re.search(pat, c):
            return g
    return str(col).strip()


PALETTE = {
    "navy": "#0B2545", "navy2": "#13315C", "teal": "#14B8A6", "teal_light": "#99E6DC",
    "grey": "#B8C4D6", "bg": "#F3F6FA", "warn": "#F59E0B", "danger": "#EF4444",
}
GROUP_COLORS = {
    "Air Conditioner": "#0B2545", "Refrigerator": "#14B8A6", "Water Heater": "#F59E0B", "Room Heater": "#EF4444",
    "Washing Machine": "#6366F1", "Fans": "#38BDF8", "Lights": "#FACC15", "TV": "#EC4899",
    "Microwave": "#A78BFA", "Induction Cooktop": "#F97316", "Air Fryer": "#84CC16", "Motor": "#0EA5E9",
    "Mixer": "#D946EF", "Gaming PC": "#7C3AED", "Router": "#64748B", "Water Purifier": "#2DD4BF",
    "Others": "#94A3B8",
}
_FALLBACK = ["#0B2545", "#14B8A6", "#F59E0B", "#6366F1", "#38BDF8", "#EC4899", "#84CC16", "#F97316"]


def color_for(name: str) -> str:
    return GROUP_COLORS.get(name, _FALLBACK[sum(map(ord, str(name))) % len(_FALLBACK)])


DEFAULT_SETTINGS = {
    "tariff": 8.0,                 # ₹ per kWh
    "fixed_charge": 0.0,           # ₹ per month (not included in estimated bill)
    "forecast_horizon_days": 7,
    "forecast_model": "Recent-average baseline",
    "anomaly_source": "Dataset labels",   # or "Model detection"
    "anomaly_k": 3.5,              # robust-z threshold for model detection
    "anomaly_moderate_x": 1.5,     # severity: reading >= x * typical active load
    "anomaly_high_x": 2.5,
}

