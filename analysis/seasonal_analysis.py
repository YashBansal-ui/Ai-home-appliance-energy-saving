
import pandas as pd


def create_seasonal_analysis(data):

    seasonal_data = data.copy()

    # Map each month to its season
    month_to_season = {
        12: "Winter",
        1: "Winter",
        2: "Winter",
        3: "Summer",
        4: "Summer",
        5: "Summer",
        6: "Monsoon",
        7: "Monsoon",
        8: "Monsoon",
        9: "Monsoon",
        10: "Post-Monsoon",
        11: "Post-Monsoon"
    }

    seasonal_data["Season"] = (
        seasonal_data["timestamp"].dt.month.map(month_to_season)
    )

    # Calculate seasonal energy consumption
    seasonal_summary = (
        seasonal_data.groupby("Season")
        .agg(
            Total_Energy_kWh=("Energy_kWh", "sum"),
            Readings=("Energy_kWh", "count")
        )
        .reset_index()
    )

    # Calculate number of days in each season
    seasonal_summary["Days"] = (
        seasonal_summary["Readings"] / 48
    )

    # Calculate average daily consumption
    seasonal_summary["Average_Daily_Energy_kWh"] = (
        seasonal_summary["Total_Energy_kWh"] /
        seasonal_summary["Days"]
    )

    return seasonal_data, seasonal_summary
