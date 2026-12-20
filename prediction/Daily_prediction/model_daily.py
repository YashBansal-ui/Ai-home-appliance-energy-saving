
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
GB_WEIGHT = 0.30

FEATURES = [
    "Previous_1",
    "Previous_7",
    "Previous_14",
    "Month_Average",
    "Rolling_7",
    "Rolling_30"
]


def create_features(data):

    df = data.copy()

    df["Previous_1"] = df["Total_kWh"].shift(1)
    df["Previous_7"] = df["Total_kWh"].shift(7)
    df["Previous_14"] = df["Total_kWh"].shift(14)

    df["Rolling_7"] = df["Total_kWh"].shift(1).rolling(7).mean()
    df["Rolling_30"] = df["Total_kWh"].shift(1).rolling(30).mean()

    previous_month_average = (
        df.groupby(df.index.month)["Total_kWh"]
        .transform(lambda x: x.shift(1).expanding().mean())
    )

    previous_overall_average = (
        df["Total_kWh"].shift(1).expanding().mean()
    )

    df["Month_Average"] = previous_month_average.fillna(
        previous_overall_average
    )

    return df.dropna(subset=FEATURES + ["Total_kWh"])


def weighted_ensemble(lr_prediction, gb_prediction):

    return (
        lr_prediction * LR_WEIGHT
        + gb_prediction * GB_WEIGHT
    )


def evaluate_model(model, X_train, y_train, X_test, y_test):

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    predictions = np.maximum(predictions, 0)

    metrics = {
        "MAE": mean_absolute_error(y_test, predictions),
        "RMSE": np.sqrt(mean_squared_error(y_test, predictions)),
        "R2": r2_score(y_test, predictions)
    }

    return metrics, predictions


def train_models():

    data = prepare_data()

    train = data["daily"]["train"]
    test = data["daily"]["test"]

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

    print("\n========== DAILY MODEL TRAINING ==========")

    for name, model in models.items():

        metrics, predictions = evaluate_model(
            model, X_train, y_train, X_test, y_test
        )

        results[name] = metrics
        test_predictions[name] = predictions

        print(f"\n{name}")
        print("MAE:", metrics["MAE"])
        print("RMSE:", metrics["RMSE"])
        print("R2:", metrics["R2"])

    ensemble_predictions = weighted_ensemble(
        test_predictions["Linear Regression"],
        test_predictions["Gradient Boosting"]
    )

    ensemble_metrics = {
        "MAE": mean_absolute_error(y_test, ensemble_predictions),
        "RMSE": np.sqrt(mean_squared_error(y_test, ensemble_predictions)),
        "R2": r2_score(y_test, ensemble_predictions)
    }

    results["Ensemble"] = ensemble_metrics
    test_predictions["Ensemble"] = ensemble_predictions

    print("\nWeighted Ensemble (70:30)")
    print("MAE:", ensemble_metrics["MAE"])
    print("RMSE:", ensemble_metrics["RMSE"])
    print("R2:", ensemble_metrics["R2"])

    test_output = pd.DataFrame(
        test_predictions,
        index=y_test.index
    )

    test_output.insert(0, "Actual", y_test)

    # Retrain all models using complete historical data

    X_all = featured_data[FEATURES]
    y_all = featured_data["Total_kWh"]

    for model in models.values():
        model.fit(X_all, y_all)

    return models, results, test_output, full_data


def predict_next_7_days(models, historical_data):

    history = historical_data["Total_kWh"].tolist()
    last_date = historical_data.index[-1]

    predictions = []

    for i in range(1, 8):

        next_date = last_date + pd.Timedelta(days=i)

        values = pd.Series(history)

        previous_1 = values.iloc[-1]
        previous_7 = values.iloc[-7]
        previous_14 = values.iloc[-14]

        rolling_7 = values.iloc[-7:].mean()
        rolling_30 = values.iloc[-30:].mean()

        month_values = [
            historical_data["Total_kWh"].iloc[j]
            for j in range(len(historical_data))
            if historical_data.index[j].month == next_date.month
        ]

        month_values += [
            predictions[j]["Ensemble"]
            for j in range(len(predictions))
            if (last_date + pd.Timedelta(days=j + 1)).month == next_date.month
        ]

        month_average = (
            np.mean(month_values)
            if month_values
            else values.mean()
        )

        features = pd.DataFrame([[
            previous_1,
            previous_7,
            previous_14,
            month_average,
            rolling_7,
            rolling_30
        ]], columns=FEATURES)

        lr_prediction = max(
            float(models["Linear Regression"].predict(features)[0]),
            0
        )

        gb_prediction = max(
            float(models["Gradient Boosting"].predict(features)[0]),
            0
        )

        ensemble = float(
            weighted_ensemble(lr_prediction, gb_prediction)
        )

        model_predictions = {
            "Linear Regression": lr_prediction,
            "Gradient Boosting": gb_prediction,
            "Ensemble": ensemble
        }

        predictions.append(model_predictions)

        history.append(ensemble)

    output = pd.DataFrame(
        predictions,
        index=pd.date_range(
            start=last_date + pd.Timedelta(days=1),
            periods=7
        )
    )

    output.index.name = "Date"

    return output


def main():

    models, results, test_output, full_data = train_models()

    future_predictions = predict_next_7_days(
        models, full_data
    )

    output = {
        "metrics": results,
        "test_predictions": test_output,
        "future_predictions": future_predictions,
        "features": FEATURES
    }

    joblib.dump(output, OUTPUT_FILE)

    print("\n========== NEXT 7 DAYS PREDICTION ==========")
    print(future_predictions.round(2))

    print("\nOutput saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
