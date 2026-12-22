"""
Loads prediction/DATASET/power_data.csv into a `Dataset`:

    ds.raw        processed frame from analysis/preprocessing.py: your columns + timestamp, Total_Power_W, Energy_kWh
                  (appliance columns are power in W per 30-minute reading)
    ds.appliances the 33 appliance column names
    ds.hourly     kWh per hour, appliances grouped (Fan 2..8 -> Fans ...) + 'Total'. Used by the dashboard pages.
"""
from __future__ import annotations
from dataclasses import dataclass
import pandas as pd

from analysis.preprocessing import preprocess_data
from .config import DATA_PATH, DATASET_YEAR, META_COLS, group_of


@dataclass
class Dataset:
    raw: pd.DataFrame
    appliances: list
    hourly: pd.DataFrame
    name: str
    year: int

    @property
    def key(self) -> str:                 # changes whenever the file changes (used as a cache key)
        return f"{self.name}|{len(self.raw)}|{self.raw['Total_Power_W'].sum():.1f}"


def build_dataset(raw_df: pd.DataFrame, name: str = "power_data.csv", year: int = DATASET_YEAR) -> Dataset:
    raw, apps = preprocess_data(raw_df)
    kwh = raw.set_index("timestamp")[apps] * 0.5 / 1000
    grouped = kwh.T.groupby({c: group_of(c) for c in apps}).sum().T
    hourly = grouped.resample("1h").sum()
    hourly = hourly[hourly.sum().sort_values(ascending=False).index]
    hourly["Total"] = hourly.sum(axis=1)
    return Dataset(raw=raw, appliances=apps, hourly=hourly, name=name, year=year)


def load_dataset(path=DATA_PATH) -> Dataset:
    return build_dataset(pd.read_csv(path), name=path.name)


# ------------------------------------------------------------------ upload validation (same rules as prediction/Data_prepare.py)
def read_upload(file) -> pd.DataFrame:
    """CSV (even if named .xls) or a real Excel file."""
    try:
        df = pd.read_csv(file)
    except Exception:
        file.seek(0)
        df = pd.read_excel(file)
    df.columns = [str(c).strip() for c in df.columns]
    return df.rename(columns={c: "PC" for c in df.columns if c.startswith("PC(")})



def validate_upload(df: pd.DataFrame) -> dict:
    """Returns {'ok': bool, 'issues': [(level, message)], 'appliances': [...]}"""

    issues = []

    for col in ["Month", "Date", "day", "hour", "minute"]:
        if col not in df.columns:
            issues.append(("error", f"Missing required column: {col}"))

    # Add default year for older datasets
    if "Year" not in df.columns:
        df["Year"] = 2025
    else:
        df["Year"] = pd.to_numeric(df["Year"], errors="coerce")

        if df["Year"].isna().any():
            issues.append(("error", "Missing or invalid Year values found."))

        elif not (df["Year"] % 1 == 0).all():
            issues.append(("error", "Year values must be integers."))

        else:
            df["Year"] = df["Year"].astype(int)

    apps = [c for c in df.columns if c not in META_COLS + ["Reading_ID", "Year"]]

    if not apps:
        issues.append(("error", "No appliance columns found."))

    if not any(l == "error" for l, _ in issues):

        num = df[apps].apply(pd.to_numeric, errors="coerce")

        if num.isnull().any().any():
            bad = num.columns[num.isnull().any()].tolist()
            issues.append(("error", f"Missing or non-numeric readings in: {', '.join(map(str, bad[:5]))}"))

        elif (num < 0).any().any():
            issues.append(("error", "Negative power readings found."))

        if not df["hour"].between(1, 24).all():
            issues.append(("error", "'hour' must be between 1 and 24."))

        if not df["minute"].isin([0, 1]).all():
            issues.append(("error", "'minute' must be 0 or 1 (first / second half-hour)."))

        if not any(l == "error" for l, _ in issues):

            ts = pd.to_datetime({
                "year": df["Year"],
                "month": df["Month"],
                "day": df["Date"]
            }, errors="coerce")

            ts = (
                ts
                + pd.to_timedelta(df["hour"] - 1, unit="h")
                + pd.to_timedelta(df["minute"] * 30, unit="m")
            )

            if ts.isna().any():
                issues.append(("error", f"{int(ts.isna().sum())} rows have invalid dates or timestamps."))

            if ts.duplicated().any():
                issues.append(("error", "Duplicate timestamps found."))

            per_day = df.groupby(["Year", "Month", "Date"]).size()

            if (per_day != 48).any():
                issues.append(("warning", f"{int((per_day != 48).sum())} days do not have exactly 48 readings."))

    return {
        "ok": not any(l == "error" for l, _ in issues),
        "issues": issues,
        "appliances": apps
    }
