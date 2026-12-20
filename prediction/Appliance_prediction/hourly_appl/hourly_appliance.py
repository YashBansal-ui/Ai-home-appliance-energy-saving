
import sys
import joblib
import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


PROJECT_DIR = next(
    parent for parent in Path(__file__).resolve().parents
    if (parent / "Data_prepare.py").exists()
)

sys.path.insert(0, str(PROJECT_DIR))

from Data_prepare import prepare_data


OUTPUT_FILE = Path(__file__).resolve().parent / "output.pkl"


FEATURES = [
    "Previous_1",
    "Previous_24",
    "Previous_168",
    "Rolling_24",
    "Month"
]


def create_features(series):

    df = pd.DataFrame({"Target": series})

    power = df["Target"]

    df["Previous_1"] = power.shift(1)
    df["Previous_24"] = power.shift(24)
    df["Previous_168"] = power.shift(168)

    df["Rolling_24"] = power.shift(1).rolling(24).mean()

    df["Month"] = df.index.month

    return df.dropna(subset=FEATURES + ["Target"])


def calculate_metrics(actual, predictions):

    return {
        "MAE": mean_absolute_error(actual, predictions),
        "RMSE": np.sqrt(mean_squared_error(actual, predictions)),
        "R2": r2_score(actual, predictions)
    }


def create_models():

    return {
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


def train_models():

    data = prepare_data()

    train = data["hourly"]["train"]
    test = data["hourly"]["test"]

    full_data = pd.concat([train, test])

    appliances = data["appliances"]

    all_models = {}
    all_results = {}
    all_test_predictions = {}

    print("\n========== APPLIANCE HOURLY MODEL TRAINING ==========")

    for appliance in appliances:

        column = f"{appliance}_kWh"

        featured_data = create_features(full_data[column])

        train_features = featured_data.loc[
            featured_data.index.isin(train.index)
        ]

        test_features = featured_data.loc[
            featured_data.index.isin(test.index)
        ]

        X_train = train_features[FEATURES]
        y_train = train_features["Target"]

        X_test = test_features[FEATURES]
        y_test = test_features["Target"]

        models = create_models()

        results = {}
        predictions = {}

        for name, model in models.items():

            model.fit(X_train, y_train)

            pred = np.maximum(model.predict(X_test), 0)

            results[name] = calculate_metrics(y_test, pred)
            predictions[name] = pred

        ensemble = np.mean(
            list(predictions.values()), axis=0
        )

        results["Ensemble"] = calculate_metrics(y_test, ensemble)
        predictions["Ensemble"] = ensemble

        test_output = pd.DataFrame(
            predictions,
            index=y_test.index
        )

        test_output.insert(0, "Actual", y_test)

        # Retrain models using all available historical data

        X_all = featured_data[FEATURES]
        y_all = featured_data["Target"]

        for model in models.values():
            model.fit(X_all, y_all)

        all_models[appliance] = models
        all_results[appliance] = results
        all_test_predictions[appliance] = test_output

        print(f"\n{appliance}")

        for name, metrics in results.items():

            print(
                f"{name}: "
                f"MAE={metrics['MAE']:.4f}, "
                f"RMSE={metrics['RMSE']:.4f}, "
                f"R2={metrics['R2']:.4f}"
            )

    return all_models, all_results, all_test_predictions, full_data, appliances


def predict_next_72_hours(models, historical_data, appliances):

    all_predictions = {}

    for appliance in appliances:

        history = historical_data[f"{appliance}_kWh"].copy()

        models_for_appliance = models[appliance]

        predictions = []

        for i in range(72):

            next_time = history.index[-1] + pd.Timedelta(hours=1)

            features = pd.DataFrame([{
                "Previous_1": history.iloc[-1],
                "Previous_24": history.iloc[-24],
                "Previous_168": history.iloc[-168],
                "Rolling_24": history.iloc[-24:].mean(),
                "Month": next_time.month
            }], columns=FEATURES)

            model_predictions = {
                name: max(float(model.predict(features)[0]), 0)
                for name, model in models_for_appliance.items()
            }

            ensemble = np.mean(list(model_predictions.values()))

            model_predictions["Ensemble"] = float(ensemble)

            predictions.append(model_predictions)

            history.loc[next_time] = ensemble

        output = pd.DataFrame(
            predictions,
            index=pd.date_range(
                start=historical_data.index[-1] + pd.Timedelta(hours=1),
                periods=72,
                freq="h"
            )
        )

        output.index.name = "DateTime"

        all_predictions[appliance] = output

    return all_predictions


def main():

    models, results, test_predictions, full_data, appliances = train_models()

    future_predictions = predict_next_72_hours(
        models, full_data, appliances
    )

    output = {
        "metrics": results,
        "test_predictions": test_predictions,
        "future_predictions": future_predictions,
        "features": FEATURES,
        "appliances": appliances
    }

    joblib.dump(output, OUTPUT_FILE)

    print("\n========== NEXT 72 HOURS APPLIANCE PREDICTIONS ==========")

    for appliance, predictions in future_predictions.items():

        print(f"\n{appliance}")
        print(predictions.round(3))

    print("\nOutput saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
