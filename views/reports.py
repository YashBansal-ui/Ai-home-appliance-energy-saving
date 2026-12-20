import pandas as pd
import streamlit as st
from core import forecasts, metrics, services
from core.state import get_dataset, header, tariff
from core.theme import footer

ds, rate = get_dataset(), tariff()
df = ds.hourly
s, e, ps, pe = header("Reports", "Review and download your usage, cost, and forecast data.", df)

usage = metrics.daily(metrics.slice_period(df, s, e)).round(3)
cost = usage[["Total"]].rename(columns={"Total": "energy_kwh"})
cost["cost_inr"] = cost["energy_kwh"] * rate
an = services.get_anomalies(ds)
an = an[(an.timestamp >= s) & (an.timestamp < e + pd.Timedelta(days=1))].set_index("timestamp")

cards = [("Energy usage", f"{usage['Total'].sum():,.1f} kWh", "Daily kWh per appliance group.", usage, "energy_usage.csv"),
         ("Cost breakdown", f"₹{cost['cost_inr'].sum():,.0f}", f"At ₹{rate:.2f}/kWh; excludes fixed charges and taxes.", cost, "cost_breakdown.csv"),
         ("Anomalies", f"{len(an)}", "Flagged readings in the selected period.", an, "anomalies.csv")]

house = forecasts.get("daily_household")                           # from your trained models
if house is not None:
    f = house["future_predictions"][["Ensemble"]].rename(columns={"Ensemble": "predicted_kwh"})
    f["est_cost_inr"] = f["predicted_kwh"] * rate
    cards.append(("Household forecast", f"{f['predicted_kwh'].sum():,.1f} kWh", "Next 7 days with estimated cost.", f, "forecast_household_daily.csv"))
app = forecasts.get("daily_appliances")
if app is not None:
    rows = {a: d["Linear Regression"] for a, d in app["future_predictions"].items()}
    f = pd.DataFrame(rows)
    cards.append(("Appliance forecast", f"{f.values.sum():,.1f} kWh", "Next 3 days per appliance (kWh).", f, "forecast_appliances_daily.csv"))

for start in range(0, len(cards), 3):
    for col, (title, value, note, data, fname) in zip(st.columns(3), cards[start:start + 3]):
        with col.container(border=True):
            st.caption(title)
            st.markdown(f"### {value}")
            st.caption(note)
            st.download_button("⬇ Download CSV", data.to_csv().encode(), fname, "text/csv", key=fname)
footer(ds.name)
