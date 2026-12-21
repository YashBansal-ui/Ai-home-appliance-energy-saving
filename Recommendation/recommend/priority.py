
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[2]

HISTORICAL_DIR = PROJECT_DIR / "Recommendation" / "anomly_detection" / "historical_anomly"
PREDICTED_DIR = PROJECT_DIR / "Recommendation" / "anomly_detection" / "predicted_anomly"


def percentage_priority(file):

    try:
        data = pd.read_csv(file)
    except (FileNotFoundError, pd.errors.EmptyDataError):
        return pd.DataFrame()

    if data.empty:
        return pd.DataFrame()

    data = data.sort_values(
        by="Percentage_Higher",
        ascending=False
    ).reset_index(drop=True)

    return data


def historical_priority():

    household = percentage_priority(
        HISTORICAL_DIR / "total_daily_anomalies.csv"
    )

    appliance = percentage_priority(
        HISTORICAL_DIR / "appliance_anomalies.csv"
    )

    return household, appliance


def predicted_priority():

    household = percentage_priority(
        PREDICTED_DIR / "predicted_total_daily_anomalies.csv"
    )

    appliance = percentage_priority(
        PREDICTED_DIR / "predicted_appliance_daily_anomalies.csv"
    )

    return household, appliance


if __name__ == "__main__":

    household, appliance = predicted_priority()

    print("\n========== HOUSEHOLD PRIORITY ==========")
    print(household)

    print("\n========== APPLIANCE PRIORITY ==========")
    print(appliance)
