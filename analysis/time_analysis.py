import pandas as pd
import numpy as np

WEEKEND_DAYS = (6, 7)     # value of the dataset's own `day` column (1=Mon ... 7=Sun)


def create_hourly_analysis(data):
    # Average energy per 30-min reading for each hour of the day
    hourly = (
        data.groupby(data["timestamp"].dt.hour)["Energy_kWh"]
        .mean()
        .reset_index()
    )
    hourly.columns = ["Hour", "Average_Energy_kWh"]
    return hourly


def create_weekly_analysis(data):
    daily = (
        data.groupby(data["timestamp"].dt.date)["Energy_kWh"]
        .sum()
        .reset_index()
    )
    daily.columns = ["Date", "Daily_Energy_kWh"]
    daily["Date"] = pd.to_datetime(daily["Date"])

    # FIX: use the dataset's own weekday column (`day`), not the calendar.
    # In this dataset day 1 = Jan 1, so the calendar weekday does not match it, and the
    # calendar version showed weekend < weekday although the data says the opposite.
    if "day" in data.columns:
        weekday_number = data.groupby(data["timestamp"].dt.date)["day"].first().values
        is_weekend = np.isin(weekday_number, WEEKEND_DAYS)
    else:
        is_weekend = daily["Date"].dt.day_of_week >= 5
    daily["Day_Type"] = np.where(is_weekend, "Weekend", "Weekday")

    weekly_summary = (
        daily.groupby("Day_Type")["Daily_Energy_kWh"]
        .mean()
        .reset_index()
    )
    return daily, weekly_summary
