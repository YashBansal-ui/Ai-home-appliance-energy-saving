
import sys
import joblib
import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Data_prepare import prepare_data


OUTPUT_FILE = Path(__file__).resolve().parent / "output.pkl"

LR_WEIGHT = 0.70
RF_WEIGHT = 0.30

FEATURES = [
    "Previous_1",
    "Previous_24",
    "Previous_168",
    "Rolling_24",
    "Rolling_168",
    "Hour_Sin",
    "Hour_Cos",
    "Day_Sin",
    "Day_Cos",
    "Month"
]


def create_features(data):

    df = data.copy()

    power = df["Total_kWh"]

    df["Previous_1"] = power.shift(1)
    df["Previous_24"] = power.shift(24)
    df["Previous_168"] = power.shift(168)

    df["Rolling_24"] = power.shift(1).rolling(24).mean()
    df["Rolling_168"] = power.shift(1).rolling(168).mean()

    df["Hour_Sin"] = np.sin(2 * np.pi * df.index.hour / 24)
    df["Hour_Cos"] = np.cos(2 * np.pi * df.index.hour / 24)

    df["Day_Sin"] = np.sin(2 * np.pi * df.index.dayofweek / 7)
    df["Day_Cos"] = np.cos(2 * np.pi * df.index.dayofweek / 7)

    df["Month"] = df.index.month

    return df.dropna(subset=FEATURES + ["Total_kWh"])


def weighted_ensemble(lr_prediction, rf_prediction):

    return (
        lr_prediction * LR_WEIGHT +
        rf_prediction * RF_WEIGHT
    )


def calculate_metrics(actual, predictions):

    return {
        "MAE": mean_absolute_error(actual, predictions),
        "RMSE": np.sqrt(mean_squared_error(actual, predictions)),
        "R2": r2_score(actual, predictions)
    }


def train_models():

    data = prepare_data()

    train = data["hourly"]["train"]
    test = data["hourly"]["test"]

    full_data = pd.concat([train, test])

    featured_data = create_features(full_data)

    train_features = featured_data.loc[
        featured_data.index.isin(train.index)
    ]

    test_features = featured_data.loc[
        featured_data.index.isin(test.index)
    ]

    X_train = train_features[FEATURES]
    y_train = train_features["Total_kWh"]

    X_test = test_features[FEATURES]
    y_test = test_features["Total_kWh"]

    models = {
        "Linear Regression": LinearRegression(),

        "Random Forest": RandomForestRegressor(
            n_estimators=200,
            random_state=42,
            n_jobs=-1
        ),

        "Gradient Boosting": GradientBoostingRegressor(
            n_estimators=200,
            learning_rate=0.05,
            max_depth=3,
            random_state=42
        )
    }

    results = {}
    test_predictions = {}

    print("\n========== HOURLY MODEL TRAINING ==========")

    for name, model in models.items():

        model.fit(X_train, y_train)

        predictions = model.predict(X_test)

        metrics = calculate_metrics(y_test, predictions)

        results[name] = metrics
        test_predictions[name] = predictions

        print(f"\n{name}")
        print("MAE:", metrics["MAE"])
        print("RMSE:", metrics["RMSE"])
        print("R2:", metrics["R2"])

    ensemble_predictions = weighted_ensemble(
        test_predictions["Linear Regression"],
        test_predictions["Random Forest"]
    )

    ensemble_metrics = calculate_metrics(
        y_test, ensemble_predictions
    )

    results["Ensemble"] = ensemble_metrics
    test_predictions["Ensemble"] = ensemble_predictions

    print("\nWeighted Ensemble (LR 70% + RF 30%)")
    print("MAE:", ensemble_metrics["MAE"])
    print("RMSE:", ensemble_metrics["RMSE"])
    print("R2:", ensemble_metrics["R2"])

    test_output = pd.DataFrame(
        test_predictions,
        index=y_test.index
    )

    test_output.insert(0, "Actual", y_test)

    X_all = featured_data[FEATURES]
    y_all = featured_data["Total_kWh"]

    for model in models.values():
        model.fit(X_all, y_all)

    return models, results, test_output, full_data


def predict_next_24_hours(models, historical_data):

    history = historical_data["Total_kWh"].copy()

    predictions = []

    for i in range(1, 25):

        next_time = history.index[-1] + pd.Timedelta(hours=1)

        features = pd.DataFrame([{
            "Previous_1": history.iloc[-1],
            "Previous_24": history.iloc[-24],
            "Previous_168": history.iloc[-168],
            "Rolling_24": history.iloc[-24:].mean(),
            "Rolling_168": history.iloc[-168:].mean(),
            "Hour_Sin": np.sin(2 * np.pi * next_time.hour / 24),
            "Hour_Cos": np.cos(2 * np.pi * next_time.hour / 24),
            "Day_Sin": np.sin(2 * np.pi * next_time.dayofweek / 7),
            "Day_Cos": np.cos(2 * np.pi * next_time.dayofweek / 7),
            "Month": next_time.month
        }], columns=FEATURES)

        lr_prediction = float(
            models["Linear Regression"].predict(features)[0]
        )

        rf_prediction = float(
            models["Random Forest"].predict(features)[0]
        )

        ensemble = float(
            weighted_ensemble(lr_prediction, rf_prediction)
        )

        model_predictions = {
            "Linear Regression": lr_prediction,
            "Random Forest": rf_prediction,
            "Ensemble": ensemble
        }

        predictions.append(model_predictions)

        history.loc[next_time] = ensemble

    output = pd.DataFrame(
        predictions,
        index=pd.date_range(
            start=historical_data.index[-1] + pd.Timedelta(hours=1),
            periods=24,
            freq="h"
        )
    )

    output.index.name = "DateTime"

    return output


def main():

    models, results, test_output, full_data = train_models()

    future_predictions = predict_next_24_hours(
        models, full_data
    )

    output = {
        "metrics": results,
        "test_predictions": test_output,
        "future_predictions": future_predictions,
        "features": FEATURES
    }

    joblib.dump(output, OUTPUT_FILE)

    print("\n========== NEXT 24 HOURS PREDICTION ==========")
    print(future_predictions.round(2))

    print("\nOutput saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
