import joblib
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent / "output.pkl"
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

data = joblib.load(DATA_FILE)

print("Keys:", data.keys())

for key, value in data.items():
    print(f"\n{key}:")
    if isinstance(value, dict):
        for name, item in value.items():
            print(name, type(item))
            if hasattr(item, "shape"):
                print("Shape:", item.shape)
    else:
        print(type(value))

print("\nTEST PREDICTIONS")
print(data["test_predictions"].head())
print(data["test_predictions"].columns)

print("\nFUTURE PREDICTIONS")
print(data["future_predictions"])
print(data["future_predictions"].columns)

print("\nMETRICS")
print(data["metrics"])