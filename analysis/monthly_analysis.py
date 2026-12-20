
import pandas as pd


def create_monthly_analysis(data):

    # Calculate monthly total and average energy
    monthly = (
        data.set_index("timestamp")["Energy_kWh"]
        .resample("MS")
        .agg(["sum", "mean"])
        .reset_index()
    )

    monthly.columns = [
        "Month",
        "Total_Energy_kWh",
        "Average_Interval_Energy_kWh"
    ]

    # Calculate number of days in each month
    days_in_month = monthly["Month"].dt.days_in_month

    # Calculate average daily consumption
    monthly["Average_Daily_Energy_kWh"] = (
        monthly["Total_Energy_kWh"] / days_in_month
    )

    # Calculate percentage change from previous month
    monthly["Monthly_Change_Percent"] = (
        monthly["Total_Energy_kWh"].pct_change() * 100
    )

    return monthly
