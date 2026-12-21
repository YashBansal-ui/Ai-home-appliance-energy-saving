
import pandas as pd


ECO_MODE_DEVICES = [
    "AC",
    "PC",
    "Fridge",
    "WM"
]

SEASONAL_DEVICES = {
    "AC": ["Summer"],
    "Heater": ["Winter"],
    "Fan": ["Summer"],
    "Geyser": ["Winter"]
}

MONTH_SEASON = {
    1: "Winter",
    2: "Winter",
    3: "Transition",
    4: "Summer",
    5: "Summer",
    6: "Summer",
    7: "Monsoon",
    8: "Monsoon",
    9: "Monsoon",
    10: "Transition",
    11: "Winter",
    12: "Winter"
}


def seasonal_usage_rule(appliance, date):

    date = pd.to_datetime(date, errors="coerce")

    if pd.isna(date):
        return None

    current_season = MONTH_SEASON[date.month]

    for device, expected_seasons in SEASONAL_DEVICES.items():

        if appliance.lower() == device.lower():

            if current_season not in expected_seasons:
                return (
                    f"Abnormal {appliance} usage is predicted during "
                    f"{current_season}. Please check its expected usage. "
                    "Ignore this warning if the device supports "
                    "operation in this season."
                )

    return None


def appliance_excess_rule(row):

    appliance = str(row["Appliance"])
    percentage = float(row["Percentage_Higher"])

    messages = []

    if percentage > 100:

        messages.append(
            f"CRITICAL: {appliance} is predicted to consume "
            f"{percentage:.1f}% more energy than normal. "
            "Please investigate the device."
        )

    elif percentage > 70:

        message = (
            f"{appliance} is predicted to consume "
            f"{percentage:.1f}% more energy than normal."
        )

        if appliance in ECO_MODE_DEVICES:
            message += " Consider using Eco Mode if available."

        messages.append(message)

    elif percentage > 10:

        messages.append(
            f"{appliance} is predicted to consume "
            f"{percentage:.1f}% more energy than normal. "
            "Please monitor its expected usage."
        )

    if appliance.lower().startswith("light") and percentage <= 10 and percentage > 0:

        messages.append(
            f"Abnormal consumption is predicted for {appliance}. "
        )

    seasonal_message = seasonal_usage_rule(appliance, row["Date"])

    if seasonal_message:
        messages.append(seasonal_message)

    return messages if messages else None


def household_excess_rule(row):

    percentage = float(row["Percentage_Higher"])

    if percentage > 100:

        return (
            f"CRITICAL: Household energy consumption is predicted "
            f"to be {percentage:.1f}% higher than normal. "
            "Review expected appliance usage."
        )

    elif percentage > 70:

        return (
            f"Household energy consumption is predicted to be "
            f"{percentage:.1f}% higher than normal. "
            "Consider reducing unnecessary appliance usage."
        )

    elif percentage > 10:

        return (
            f"Household consumption is predicted to be "
            f"{percentage:.1f}% higher than normal. "
            "Monitor expected energy usage."
        )

    return None


def generate_appliance_recommendations(data):

    recommendations = []

    for _, row in data.iterrows():

        result = appliance_excess_rule(row)

        if result:
            recommendations.extend(result)

    return recommendations


def generate_household_recommendations(data):

    recommendations = []

    for _, row in data.iterrows():

        result = household_excess_rule(row)

        if result:
            recommendations.append(result)

    return recommendations
