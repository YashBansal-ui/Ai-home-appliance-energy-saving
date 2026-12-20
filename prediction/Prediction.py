
import joblib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

OUTPUT_FILES = {
    "daily_household": BASE_DIR / "Daily_prediction" / "output.pkl",
    "hourly_household": BASE_DIR / "Hourly_prediction" / "output.pkl",
    "daily_appliances": BASE_DIR / "Appliance_prediction" / "Daily_appl" / "output.pkl",
    "hourly_appliances": BASE_DIR / "Appliance_prediction" / "hourly_appl" / "output.pkl"
}


def load_output(name):
    file_path = OUTPUT_FILES[name]

    if not file_path.exists():
        raise FileNotFoundError(f"Prediction output not found: {file_path}")

    return joblib.load(file_path)


def get_daily_household():
    data = load_output("daily_household")
    predictions = data["future_predictions"]

    return predictions[["Ensemble"]].rename(
        columns={"Ensemble": "Predicted_kWh"}
    )


def get_hourly_household():
    data = load_output("hourly_household")
    predictions = data["future_predictions"]

    return predictions[["Ensemble"]].rename(
        columns={"Ensemble": "Predicted_kWh"}
    )


def get_daily_appliances():
    data = load_output("daily_appliances")
    return data["future_predictions"]


def get_hourly_appliances():
    data = load_output("hourly_appliances")
    return data["future_predictions"]


def get_all_predictions():
    return {
        "daily_household": get_daily_household(),
        "hourly_household": get_hourly_household(),
        "daily_appliances": get_daily_appliances(),
        "hourly_appliances": get_hourly_appliances()
    }


if __name__ == "__main__":
    predictions = get_all_predictions()

    for name, data in predictions.items():
        print(f"\n========== {name.upper()} ==========")
        print(data)
