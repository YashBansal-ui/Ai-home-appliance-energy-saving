
import pandas as pd


def create_daily_analysis(data):

    # Calculate total energy consumed each day
    daily = (
        data.set_index("timestamp")["Energy_kWh"]
        .resample("D")
        .sum()
        .reset_index()
    )

    daily.columns = ["Date", "Daily_Energy_kWh"]

    # Calculate 7-day rolling average
    daily["7_Day_Average"] = (
        daily["Daily_Energy_kWh"]
        .rolling(window=7)
        .mean()
    )

    return daily
