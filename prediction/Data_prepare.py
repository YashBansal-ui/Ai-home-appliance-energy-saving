import pandas as pd
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent / "DATASET/power_data.csv"
TEST_SIZE = 0.20
YEAR = 2025


def prepare_data():

    df = pd.read_csv(DATA_FILE)

    required = ["Month", "Date", "day", "hour", "minute"]

    for col in required:
        if col not in df.columns:
            raise ValueError(f"Missing required column: {col}")

    if "Year" not in df.columns:
        df["Year"] = YEAR
    else:
        df["Year"] = pd.to_numeric(df["Year"], errors="coerce")

        if df["Year"].isnull().any():
            raise ValueError("Missing or invalid Year values found.")

        if not (df["Year"] % 1 == 0).all():
            raise ValueError("Year values must be integers.")

        df["Year"] = df["Year"].astype(int)

    metadata = [
        "Reading_ID", "Year", "Month", "day", "hour", "minute",
        "Date", "Anomaly_Flag", "Anomaly_Appliance"
    ]

    appliances = [col for col in df.columns if col not in metadata]

    if not appliances:
        raise ValueError("No appliance columns found.")

    df[appliances] = df[appliances].apply(pd.to_numeric, errors="coerce")

    if df[appliances].isnull().any().any():
        raise ValueError("Missing or invalid appliance readings found.")

    if (df[appliances] < 0).any().any():
        raise ValueError("Negative power readings found.")

    if not df["hour"].between(1, 24).all():
        raise ValueError("Hour values must be between 1 and 24.")

    if not df["minute"].isin([0, 1]).all():
        raise ValueError("Minute values must be 0 or 1.")

    df["DateTime"] = (
        pd.to_datetime({
            "year": df["Year"],
            "month": df["Month"],
            "day": df["Date"]
        })
        + pd.to_timedelta(df["hour"] - 1, unit="h")
        + pd.to_timedelta(df["minute"] * 30, unit="m")
    )

    df = df.sort_values("DateTime").reset_index(drop=True)

    duplicates = df[df["DateTime"].duplicated(keep=False)]

    if not duplicates.empty:
        print("\nDuplicate timestamps detected:")
        print(
            duplicates[
                ["Year", "Month", "Date", "hour", "minute", "DateTime"]
            ].sort_values("DateTime").to_string(index=False)
        )
        raise ValueError("Duplicate timestamps found.")

    power = df.set_index("DateTime")[appliances] / 1000

    power["Total_kW"] = power.sum(axis=1)

    hourly_power = power.resample("h").mean()
    hourly_energy = power.resample("h").sum() * 0.5

    hourly = pd.DataFrame(index=hourly_power.index)

    hourly["Total_kW"] = hourly_power["Total_kW"]
    hourly["Total_kWh"] = hourly_energy["Total_kW"]

    for appliance in appliances:
        hourly[f"{appliance}_kW"] = hourly_power[appliance]
        hourly[f"{appliance}_kWh"] = hourly_energy[appliance]

    daily_energy = power.resample("D").sum() * 0.5

    daily = pd.DataFrame(index=daily_energy.index)

    daily["Total_kWh"] = daily_energy["Total_kW"]

    for appliance in appliances:
        daily[f"{appliance}_kWh"] = daily_energy[appliance]

    hourly = hourly.dropna()
    daily = daily.dropna()

    def split_data(data):

        split_index = int(len(data) * (1 - TEST_SIZE))

        train = data.iloc[:split_index].copy()
        test = data.iloc[split_index:].copy()

        return train, test

    daily_train, daily_test = split_data(daily)
    hourly_train, hourly_test = split_data(hourly)

    return {
        "daily": {
            "train": daily_train,
            "test": daily_test
        },

        "hourly": {
            "train": hourly_train,
            "test": hourly_test
        },

        "appliances": appliances
    }


if __name__ == "__main__":

    data = prepare_data()

    print("\n========== DATA PREPARATION ==========")

    for name in ["daily", "hourly"]:

        train = data[name]["train"]
        test = data[name]["test"]

        print(f"\n{name.upper()} DATA")
        print("Training rows:", len(train))
        print("Testing rows:", len(test))
        print("Training period:", train.index.min(), "to", train.index.max())
        print("Testing period:", test.index.min(), "to", test.index.max())

    print("\nNumber of appliances:", len(data["appliances"]))
