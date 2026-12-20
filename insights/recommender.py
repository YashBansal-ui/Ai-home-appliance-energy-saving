"""
RECOMMENDATIONS – rule-based. Edit RULES to change tips / typical savings, or replace recommend() with an ML version.
Output: list of dicts {appliance, title, reason, priority, saving_kwh, saving_rs}
"""
from __future__ import annotations
import pandas as pd

# appliance group -> (title, tip, typical saving as a fraction of that appliance's energy)
RULES = {
    "Air Conditioner": ("Set AC to 24–26 °C", "AC is usually the biggest load; each +1 °C setpoint saves ~6%.", 0.12),
    "Water Heater": ("Use a geyser timer", "Heating water only when needed cuts standby losses.", 0.15),
    "Room Heater": ("Use the room heater with a thermostat/timer", "Heaters draw 1–2 kW; a timer avoids running it unattended.", 0.15),
    "Refrigerator": ("Check door seals & temperature", "Good seals and a 3–5 °C setting keep the compressor from over-running.", 0.07),
    "Washing Machine": ("Run full loads on cold wash", "Cold, full loads use far less heating energy.", 0.20),
    "Fans": ("Switch to BLDC fans", "BLDC fans use ~50% less power than conventional ones.", 0.25),
    "Lights": ("Move to LED lighting", "LEDs use ~75% less energy than incandescent/CFL.", 0.30),
    "TV": ("Cut standby power", "Use a smart strip so TVs/consoles don't idle overnight.", 0.10),
    "Microwave": ("Unplug when idle", "Clock displays draw power around the clock.", 0.05),
    "Induction Cooktop": ("Use flat-bottom, lidded cookware", "Matching pot size and lids shortens cooking time.", 0.10),
    "Air Fryer": ("Batch your air-fryer cooking", "Preheating for small batches wastes energy.", 0.10),
    "Gaming PC": ("Enable sleep / power-saving profiles", "A high-end PC idles at high draw; sleep after 15 min of inactivity.", 0.20),
    "Motor": ("Run the pump on a timer", "Stop the motor when the tank is full; check for leaks and clogging.", 0.12),
    "Mixer": ("Use short pulses", "Pulse mode is enough for most jobs.", 0.05),
    "Water Purifier": ("Switch the purifier off when away", "Pumps and UV lamps draw power even when idle.", 0.10),
}


def recommend(df_period: pd.DataFrame, tariff: float, top_n: int = 5) -> list[dict]:
    total = df_period["Total"].sum()
    if not total:
        return []
    recs = []
    for app, (title, why, frac) in RULES.items():
        if app not in df_period:
            continue
        energy = float(df_period[app].sum())
        share = energy / total
        if share < 0.02:
            continue
        saving = energy * frac
        recs.append({"appliance": app, "title": title, "reason": f"{why} It is {share*100:.0f}% of your usage.",
                     "saving_kwh": saving, "saving_rs": saving * tariff})
    recs.sort(key=lambda r: r["saving_rs"], reverse=True)
    for i, r in enumerate(recs):
        r["priority"] = "High" if i < 2 else "Medium" if i < 4 else "Low"
    return recs[:top_n]
