
import sys
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))


# ---------- IMPORTS ----------

from anomly_prepare.historical_reco import (
    House_anomly_list as historical_house_anomalies,
    Appliance_anomly_list as historical_appliance_anomalies
)

from anomly_prepare.predicto_reco import (
    House_anomly_list as predicted_house_anomalies,
    Appliance_anomly_list as predicted_appliance_anomalies
)

from recommend.priority import (
    historical_priority,
    predicted_priority
)

from recommend.rules.rules_historical import (
    household_excess_rule as historical_house_rule,
    appliance_excess_rule as historical_appliance_rule
)

from recommend.rules.rules_future import (
    household_excess_rule as predicted_house_rule,
    appliance_excess_rule as predicted_appliance_rule
)

from recommend.Random_tips import get_random_tips


# ---------- DATE FORMATTING ----------

def format_date(date_value):

    try:
        return pd.to_datetime(date_value).strftime("%d %b %Y")
    except (ValueError, TypeError):
        return str(date_value)


# ---------- ANOMALY SHOWCASE ----------

def get_historical_anomaly_table():

    household = historical_house_anomalies()
    appliances = historical_appliance_anomalies()

    return household + appliances


def get_predicted_anomaly_table():

    household = predicted_house_anomalies()
    appliances = predicted_appliance_anomalies()

    return household + appliances


def display_anomalies(anomalies):

    if not anomalies:
        print("No anomalies available.")
        return

    for anomaly in anomalies:
        print(anomaly)
        print()


# ---------- RULE OUTPUT FORMATTING ----------

def format_rule_output(result):

    if result is None:
        return None

    if isinstance(result, list):
        return " ".join(result)

    return str(result)


# ---------- RECOMMENDATION GENERATION ----------

def priority_label(percentage):
    """Same bands as the rules: >100 CRITICAL, >70 high, >10 monitor."""

    if percentage > 100:
        return "Critical"
    if percentage > 70:
        return "High"
    if percentage > 10:
        return "Medium"
    return "Low"


def _candidate(row, message, subject=None):

    percentage = float(row["Percentage_Higher"])

    return {
        "type": "appliance" if subject else "household",
        "percentage": percentage,
        "priority": priority_label(percentage),
        "date": format_date(row["Date"]),
        "appliance": subject,
        "excess_kwh": float(row["Excess_kWh"]) if "Excess_kWh" in row else None,
        "message": message,
    }


def build_recommendations(
    household_data,
    appliance_data,
    house_rule,
    appliance_rule
):

    household_candidates = []
    appliance_candidates = []

    # Generate all valid household recommendations
    for _, row in household_data.iterrows():

        message = format_rule_output(house_rule(row))

        if message:
            household_candidates.append(_candidate(row, message))

    # Generate all valid appliance recommendations
    for _, row in appliance_data.iterrows():

        message = format_rule_output(appliance_rule(row))

        if message:
            appliance_candidates.append(
                _candidate(row, message, str(row["Appliance"]))
            )

    # Sort household recommendations by percentage
    household_candidates.sort(
        key=lambda item: item["percentage"],
        reverse=True
    )

    # Sort appliance recommendations by percentage
    appliance_candidates.sort(
        key=lambda item: item["percentage"],
        reverse=True
    )

    # ---------- FINAL RECOMMENDATION LIST ----------

    items = []

    # Add all household recommendations
    items.extend(household_candidates)

    # Add random energy-saving tips
    for tip in get_random_tips(3):

        items.append({
            "type": "tip",
            "message": tip,
            "priority": None,
            "date": None,
            "appliance": None,
            "percentage": None,
            "excess_kwh": None
        })

    # Add all appliance recommendations
    items.extend(appliance_candidates)

    return items


def item_to_text(item):

    if item["type"] in ("household", "appliance"):
        return f"Date: {item['date']}\n{item['message']}"

    return item["message"]


def generate_recommendations(
    household_data,
    appliance_data,
    house_rule,
    appliance_rule
):

    items = build_recommendations(
        household_data,
        appliance_data,
        house_rule,
        appliance_rule
    )

    return [item_to_text(item) for item in items]


# ---------- HISTORICAL RECOMMENDATIONS ----------

def get_historical_recommendations():

    household, appliances = historical_priority()

    return generate_recommendations(
        household,
        appliances,
        historical_house_rule,
        historical_appliance_rule
    )


# ---------- PREDICTED RECOMMENDATIONS ----------

def get_predicted_recommendations():

    household, appliances = predicted_priority()

    return generate_recommendations(
        household,
        appliances,
        predicted_house_rule,
        predicted_appliance_rule
    )


# ---------- STRUCTURED VERSIONS (used by the website) ----------

def get_historical_recommendation_items():

    household, appliances = historical_priority()

    return build_recommendations(
        household,
        appliances,
        historical_house_rule,
        historical_appliance_rule
    )


def get_predicted_recommendation_items():

    household, appliances = predicted_priority()

    return build_recommendations(
        household,
        appliances,
        predicted_house_rule,
        predicted_appliance_rule
    )


# ---------- DISPLAY RECOMMENDATIONS ----------

def display_recommendations(recommendations):

    if not recommendations:
        print("No recommendations available.")
        return

    for recommendation in recommendations:
        print(recommendation)
        print()


# ---------- MAIN TESTING ----------

'''if __name__ == "__main__":

    print("\n========== HISTORICAL ANOMALIES ==========\n")

    historical_anomalies = get_historical_anomaly_table()
    display_anomalies(historical_anomalies)

    print("\n========== PREDICTED ANOMALIES ==========\n")

    predicted_anomalies = get_predicted_anomaly_table()
    display_anomalies(predicted_anomalies)

    print("\n========== HISTORICAL RECOMMENDATIONS ==========\n")

    historical_recommendations = get_historical_recommendations()
    display_recommendations(historical_recommendations)

    print("\n========== PREDICTED RECOMMENDATIONS ==========\n")

    predicted_recommendations = get_predicted_recommendations()
    display_recommendations(predicted_recommendations)
'''