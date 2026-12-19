"""Simple backtest evaluation for forecasters."""
from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def evaluate_holdout(daily: pd.Series, model_factory, test_days: int = 14) -> dict:
    """Fit on all-but-test_days, predict test_days, return metrics + actual/pred series."""
    daily = daily.asfreq("D").fillna(0.0)
    if len(daily) < test_days + 14:
        test_days = max(7, len(daily) // 4)
    if len(daily) < 10:
        return {"mae": 0.0, "rmse": 0.0, "r2": 0.0, "actual": daily, "predicted": daily}
    train = daily.iloc[:-test_days]
    test = daily.iloc[-test_days:]
    model = model_factory()
    model.fit(train)
    pred = model.predict(len(test))
    pred = pd.Series(pred.values, index=test.index, name="predicted")
    actual = test.rename("actual")
    mae = float(mean_absolute_error(actual, pred))
    rmse = float(np.sqrt(mean_squared_error(actual, pred)))
    r2 = float(r2_score(actual, pred)) if len(actual) > 1 else 0.0
    return {"mae": mae, "rmse": rmse, "r2": r2, "actual": actual, "predicted": pred}
