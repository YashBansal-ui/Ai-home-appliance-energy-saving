
from datetime import datetime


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


def appliance_excess_rule(row):

    appliance = str(row["Appliance"])
    percentage = float(row["Percentage_Higher"])

    messages = []

    if percentage > 100:
        messages.append(
            f"CRITICAL: {appliance} consumed {percentage:.1f}% more energy than normal. "
            "Possible device malfunction or excessive power consumption detected. "
            "Please investigate the device."
        )

    elif percentage > 70:
        message = (
            f"{appliance} consumption is unusually high, "
            f"at {percentage:.1f}% above normal."
        )

        if appliance in ECO_MODE_DEVICES:
            message += " Consider using Eco Mode if available."

        messages.append(message)

    elif percentage > 10:
        messages.append(
            f"{appliance} consumption is {percentage:.1f}% higher than normal. "
            "Please monitor its usage."
        )

    if appliance.lower().startswith("light") and percentage <= 10:
        messages.append(
            f"{appliance} consumption has deviated from its normal level. "
            "Check for unnecessary usage or a possible fault."
        )

    seasonal_message = seasonal_usage_rule(appliance, row["Date"])

    if seasonal_message:
        messages.append(seasonal_message)

    return messages if messages else None


def seasonal_usage_rule(appliance, date):

    date = datetime.strptime(str(date), "%Y-%m-%d")
    month = date.month

    current_season = MONTH_SEASON[month]

    for device, expected_seasons in SEASONAL_DEVICES.items():

        if appliance.lower() == device.lower():

            if current_season not in expected_seasons:
                return (
                    f"Abnormal {appliance} usage detected during "
                    f"{current_season}. Please check its usage. "
                    "Ignore this warning if the device supports "
                    "operation in this season."
                )

    return None


def household_excess_rule(row):

    percentage = float(row["Percentage_Higher"])

    if percentage > 100:
        return (
            f"CRITICAL: Household consumption is {percentage:.1f}% "
            "higher than normal. Investigate overall energy usage."
        )

    elif percentage > 70:
        return (
            f"Household consumption is unusually high, "
            f"at {percentage:.1f}% above normal. Review appliance usage."
        )

    elif percentage > 10:
        return (
            f"Household consumption is {percentage:.1f}% higher than normal. "
            "Monitor overall usage."
        )

    return None
