"""Central constants. Edit here to change appliances, colours, defaults."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAMPLE_PATH = ROOT / "data" / "home_power_usage_synthetic_2025.xlsx"

APPLIANCES = [
    "Air Conditioner", "Refrigerator", "Water Heater", "Washing Machine",
    "Fans", "Lights", "TV", "Microwave", "Others",
]

# Column-name aliases -> canonical appliance (matched after normalisation, see data_loader._key)
ALIASES = {
    "ac": "Air Conditioner", "airconditioner": "Air Conditioner", "aircon": "Air Conditioner",
    "airconditioning": "Air Conditioner",
    "fridge": "Refrigerator", "refrigerator": "Refrigerator",
    "waterheater": "Water Heater", "heater": "Water Heater", "geyser": "Water Heater", "geaser": "Water Heater",
    "washingmachine": "Washing Machine", "washer": "Washing Machine", "wm": "Washing Machine",
    "fan": "Fans", "fans": "Fans", "ceilingfan": "Fans",
    "light": "Lights", "lights": "Lights", "lighting": "Lights",
    "tv": "TV", "television": "TV",
    "microwave": "Microwave", "oven": "Microwave",
    "others": "Others", "other": "Others", "misc": "Others",
    # dataset-specific extras mapped to Others
    "induction": "Others", "airfryer": "Others", "motor": "Others", "mixer": "Others",
    "router": "Others", "waterpurifyer": "Others", "waterpurifier": "Others", "pc": "Others",
}

# Column names that mean "whole-house total" (used when no per-appliance data exists)
TOTAL_KEYS = {"total", "totalenergy", "energy", "consumption", "kwh", "globalactivepower",
              "power", "usage", "load"}
TIME_KEYS = ["timestamp", "datetime", "date_time", "time", "date", "ds"]

PALETTE = {
    "navy": "#0B2545", "navy2": "#13315C", "teal": "#14B8A6", "teal_light": "#99E6DC",
    "grey": "#B8C4D6", "bg": "#F3F6FA", "warn": "#F59E0B", "danger": "#EF4444",
}
APPLIANCE_COLORS = {
    "Air Conditioner": "#0B2545", "Refrigerator": "#14B8A6", "Water Heater": "#F59E0B",
    "Washing Machine": "#6366F1", "Fans": "#38BDF8", "Lights": "#FACC15",
    "TV": "#EC4899", "Microwave": "#A78BFA", "Others": "#94A3B8",
}

DEFAULT_SETTINGS = {
    "tariff": 8.0,            # INR per kWh
    "fixed_charge": 0.0,      # INR per month
    "forecast_horizon_days": 7,
    "forecast_model": "Daily Ensemble (project model)",
    "anomaly_model": "Sklearn Isolation Forest",
    "anomaly_moderate_pct": 30,   # % above baseline -> Moderate
    "anomaly_high_pct": 100,      # % above baseline -> High
    "anomaly_window_days": 14,
}
