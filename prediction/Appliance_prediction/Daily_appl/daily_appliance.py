
import sys
import joblib
import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from Data_prepare import prepare_data


OUTPUT_FILE = Path(__file__).resolve().parent / "output.pkl"


FEATURES = [
    "Previous_1",
    "Previous_7",
    "Previous_14",
    "Month_Average",
    "Rolling_7",
    "Rolling_30"
]


def create_features(series):

    df = pd.DataFrame({"Target": series})

    power = df["Target"]

    df["Previous_1"] = power.shift(1)
    df["Previous_7"] = power.shift(7)
    df["Previous_14"] = power.shift(14)

    df["Rolling_7"] = power.shift(1).rolling(7).mean()
    df["Rolling_30"] = power.shift(1).rolling(30).mean()

    month_average = (
        df.groupby(df.index.month)["Target"]
        .transform(lambda x: x.shift(1).expanding().mean())
    )

    overall_average = power.shift(1).expanding().mean()

    df["Month_Average"] = month_average.fillna(overall_average)

    return df.dropna(subset=FEATURES + ["Target"])


def calculate_metrics(actual, predictions):

    return {
        "MAE": mean_absolute_error(actual, predictions),
        "RMSE": np.sqrt(mean_squared_error(actual, predictions)),
        "R2": r2_score(actual, predictions)
    }


def train_models():

    data = prepare_data()

    train = data["daily"]["train"]
    test = data["daily"]["test"]

    full_data = pd.concat([train, test])

    appliances = data["appliances"]

    all_models = {}
    all_results = {}
    all_test_predictions = {}

    print("\n========== APPLIANCE DAILY MODEL TRAINING ==========")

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

        model = LinearRegression()

        model.fit(X_train, y_train)

        predictions = np.maximum(model.predict(X_test), 0)

        metrics = calculate_metrics(y_test, predictions)

        results = {
            "Linear Regression": metrics
        }

        test_output = pd.DataFrame(
            {"Linear Regression": predictions},
            index=y_test.index
        )

        test_output.insert(0, "Actual", y_test)

        # Retrain using all available historical data

        X_all = featured_data[FEATURES]
        y_all = featured_data["Target"]

        model.fit(X_all, y_all)

        all_models[appliance] = model
        all_results[appliance] = results
        all_test_predictions[appliance] = test_output

        print(f"\n{appliance}")
        print("MAE:", metrics["MAE"])
        print("RMSE:", metrics["RMSE"])
        print("R2:", metrics["R2"])

    return all_models, all_results, all_test_predictions, full_data, appliances


def predict_next_3_days(models, historical_data, appliances):

    all_predictions = {}

    for appliance in appliances:

        history = historical_data[f"{appliance}_kWh"].copy()

        model = models[appliance]

        predictions = []

        for i in range(1, 4):

            next_date = history.index[-1] + pd.Timedelta(days=1)

            month_values = history[
                history.index.month == next_date.month
            ]

            month_average = (
                month_values.mean()
                if len(month_values) > 0
                else history.mean()
            )

            features = pd.DataFrame([{
                "Previous_1": history.iloc[-1],
                "Previous_7": history.iloc[-7],
                "Previous_14": history.iloc[-14],
                "Month_Average": month_average,
                "Rolling_7": history.iloc[-7:].mean(),
                "Rolling_30": history.iloc[-30:].mean()
            }], columns=FEATURES)

            prediction = max(
                float(model.predict(features)[0]), 0
            )

            predictions.append({
                "Linear Regression": prediction
            })

            history.loc[next_date] = prediction

        output = pd.DataFrame(
            predictions,
            index=pd.date_range(
                start=historical_data.index[-1] + pd.Timedelta(days=1),
                periods=3,
                freq="D"
            )
        )

        output.index.name = "Date"

        all_predictions[appliance] = output

    return all_predictions


def main():

    models, results, test_predictions, full_data, appliances = train_models()

    future_predictions = predict_next_3_days(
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

    print("\n========== NEXT 3 DAYS APPLIANCE PREDICTIONS ==========")

    for appliance, predictions in future_predictions.items():

        print(f"\n{appliance}")
        print(predictions.round(3))

    print("\nOutput saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
