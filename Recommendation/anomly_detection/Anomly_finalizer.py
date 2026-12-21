
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest


CONTAMINATION = 0.02
N_ESTIMATORS = 200
RANDOM_STATE = 42


def train_anomaly_model(values, contamination=CONTAMINATION):

    values = pd.Series(values).dropna()

    if len(values) < 10:
        raise ValueError("At least 10 valid values are required.")

    model = IsolationForest(
        n_estimators=N_ESTIMATORS,
        contamination=contamination,
        random_state=RANDOM_STATE
    )

    model.fit(values.to_numpy().reshape(-1, 1))

    return model


def detect_anomalies(model, values):

    values = pd.Series(values)

    valid = values.dropna()

    predictions = model.predict(
        valid.to_numpy().reshape(-1, 1)
    )

    scores = -model.decision_function(
        valid.to_numpy().reshape(-1, 1)
    )

    results = pd.DataFrame({
        "Actual_kWh": valid,
        "Prediction": predictions,
        "Anomaly_Score": scores
    }, index=valid.index)

    return results


def calculate_reference(
    normal_data,
    date,
    min_monthly_days=16
):

    normal_data = pd.Series(normal_data).dropna()

    if normal_data.empty:
        raise ValueError("No normal historical values available.")

    historical_average = normal_data.mean()

    monthly_data = normal_data[
        normal_data.index.month == date.month
    ]

    if len(monthly_data) >= min_monthly_days:

        reference_average = monthly_data.mean()
        reference_type = "Monthly Average"

    else:

        reference_average = historical_average
        reference_type = "Overall Average"

    return reference_average, reference_type


def calculate_anomaly_details(
    date,
    actual,
    reference_average,
    reference_type,
    anomaly_score
):

    if reference_average <= 0:
        return None

    if actual <= reference_average:
        return None

    difference = actual - reference_average

    percentage_higher = (
        difference / reference_average
    ) * 100

    return {
        "Date": date,
        "Actual_kWh": round(actual, 4),
        "Reference_Average_kWh": round(reference_average, 4),
        "Reference_Type": reference_type,
        "Excess_kWh": round(difference, 4),
        "Percentage_Higher": round(percentage_higher, 2),
        "Anomaly_Score": round(anomaly_score, 5),
        "Classification": "High Anomaly"
    }
