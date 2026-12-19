"""Recommendation engine (rule-based, easy to replace with ML/ranking)."""
from __future__ import annotations
import pandas as pd
from core.config import APPLIANCES


def recommend(df: pd.DataFrame, start, end, tariff: float) -> list[dict]:
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    cur = df.loc[(df.index >= start) & (df.index <= end + pd.Timedelta(days=1) - pd.Timedelta(seconds=1))]
    if cur.empty:
        return []
    total = float(cur["Total"].sum())
    days = max((end - start).days + 1, 1)
    recs = []

    def add(title, reason, saving_kwh, priority):
        recs.append({
            "title": title,
            "reason": reason,
            "saving_kwh": max(float(saving_kwh), 0.0),
            "saving_rs": max(float(saving_kwh) * tariff, 0.0),
            "priority": priority,
        })

    # AC
    ac = float(cur["Air Conditioner"].sum()) if "Air Conditioner" in cur else 0.0
    if ac > 0:
        add("Optimize AC schedule / setpoint",
            f"AC used {ac:.1f} kWh ({ac/total*100:.1f}% of total). Raising setpoint by 1C or trimming runtime can cut AC use ~10%.",
            ac * 0.10, "High" if ac/total > 0.35 else "Medium")

    # Water heater
    wh = float(cur["Water Heater"].sum()) if "Water Heater" in cur else 0.0
    if wh > 0:
        add("Limit water-heater runtime",
            f"Water heater used {wh:.1f} kWh. Use a timer or lower thermostat to avoid standby heating.",
            wh * 0.15, "High" if wh/total > 0.2 else "Medium")

    # Refrigerator (baseline load)
    fridge = float(cur["Refrigerator"].sum()) if "Refrigerator" in cur else 0.0
    if fridge > 0:
        add("Check refrigerator efficiency",
            f"Refrigerator is a constant load ({fridge:.1f} kWh). Ensure door seals are tight and temperature is 3-5C.",
            fridge * 0.05, "Low")

    # Lights
    lights = float(cur["Lights"].sum()) if "Lights" in cur else 0.0
    if lights > 0:
        add("Shift lighting to LED / switch off idle lights",
            f"Lights used {lights:.1f} kWh. LEDs and occupancy habits typically save ~20%.",
            lights * 0.20, "Medium" if lights/total > 0.1 else "Low")

    # Standby/Others (router/pc/motor etc grouped)
    others = float(cur["Others"].sum()) if "Others" in cur else 0.0
    if others > 0.5 * days:
        add("Reduce standby & miscellaneous load",
            f"'Others' (PC/router/appliances) used {others:.1f} kWh. Use smart plugs to cut idle standby power.",
            others * 0.10, "Medium")

    # Peak-hour usage
    peak_hours = cur.between_time("18:00", "22:00")["Total"].sum() if len(cur) else 0
    if total > 0 and peak_hours / total > 0.35:
        add("Shift flexible loads off evening peak",
            f"{peak_hours/total*100:.0f}% of usage falls in 6-10 PM. Running washing/heating outside peak can lower cost.",
            peak_hours * 0.08, "Medium")

    # sort by savings
    recs.sort(key=lambda r: r["saving_kwh"], reverse=True)
    for i, r in enumerate(recs, 1):
        r["rank"] = i
    return recs
