
import joblib
import numpy as np
from pathlib import Path
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
DATA_FILE = Path(__file__).resolve().parent / "output.pkl"
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

data = joblib.load(DATA_FILE)
df = data["test_predictions"]

actual = df["Actual"]

lr = df["Linear Regression"]
rf = df["Random Forest"]
gb = df["Gradient Boosting"]

ensembles = {
    "Linear Regression": lr,
    "Random Forest": rf,
    "Gradient Boosting": gb,
    "LR + RF": (lr + rf) / 2,
    "LR + GB": (lr + gb) / 2,
    "RF + GB": (rf + gb) / 2,
    "All Three": (lr + rf + gb) / 3,
    "Weighted LR + RF (70:30)": 0.7 * lr + 0.3 * rf,
    "Weighted LR + RF + GB (60:30:10)": 0.6 * lr + 0.3 * rf + 0.1 * gb
}

print("\n========== HOURLY ENSEMBLE COMPARISON ==========")

for name, predictions in ensembles.items():

    mae = mean_absolute_error(actual, predictions)
    rmse = np.sqrt(mean_squared_error(actual, predictions))
    r2 = r2_score(actual, predictions)

    print(f"\n{name}")
    print(f"MAE:  {mae:.4f}")
    print(f"RMSE: {rmse:.4f}")
    print(f"R2:   {r2:.4f}")
