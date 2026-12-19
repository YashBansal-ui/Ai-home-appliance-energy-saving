"""Anomaly detection.

Pluggable: replace/extend `detect_sklearn_isolation_forest` or add your own
function and register it in DETECTORS. Output must be a DataFrame with columns:
  date, appliance, energy_kwh, expected_kwh, pct_above, severity
"""
from __future__ import annotations
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from core.config import APPLIANCES


def _severity(pct_above: float, moderate: float, high: float) -> str:
    if pct_above >= high:
        return "High"
    if pct_above >= moderate:
        return "Medium"
    return "Low"


def detect_rolling_median(df: pd.DataFrame, start, end, moderate_pct=30, high_pct=100, window_days=14) -> pd.DataFrame:
    """Flag days where appliance daily kWh exceeds rolling median by a threshold."""
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    hist_start = start - pd.Timedelta(days=window_days)
    hist = df.loc[(df.index >= hist_start) & (df.index <= end + pd.Timedelta(days=1) - pd.Timedelta(seconds=1))]
    cur = df.loc[(df.index >= start) & (df.index <= end + pd.Timedelta(days=1) - pd.Timedelta(seconds=1))]
    if cur.empty:
        return pd.DataFrame(columns=["date","appliance","energy_kwh","expected_kwh","pct_above","severity"])
    rows = []
    for a in APPLIANCES:
        if a not in hist.columns:
            continue
        daily_hist = hist[a].resample("D").sum()
        daily_cur = cur[a].resample("D").sum()
        med = daily_hist.rolling(window_days, min_periods=3).median().reindex(daily_cur.index)
        overall = float(daily_hist.median()) if len(daily_hist) else 0.0
        for day, val in daily_cur.items():
            baseline = float(med.loc[day]) if pd.notna(med.loc[day]) else overall
            if baseline <= 0:
                continue
            pct = (float(val) - baseline) / baseline * 100.0
            if pct >= moderate_pct and float(val) > 0.05:
                rows.append({
                    "date": pd.Timestamp(day),
                    "appliance": a,
                    "energy_kwh": round(float(val), 3),
                    "expected_kwh": round(baseline, 3),
                    "pct_above": round(pct, 1),
                    "severity": _severity(pct, moderate_pct, high_pct),
                })
    out = pd.DataFrame(rows)
    if not out.empty:
        out = out.sort_values(["date","pct_above"], ascending=[False, False]).reset_index(drop=True)
    return out


def detect_sklearn_isolation_forest(df: pd.DataFrame, start, end, moderate_pct=30, high_pct=100, window_days=14, contamination=0.03) -> pd.DataFrame:
    """IsolationForest on daily per-appliance kWh (sklearn)."""
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    hist_start = start - pd.Timedelta(days=max(window_days, 30))
    hist = df.loc[(df.index >= hist_start) & (df.index <= end + pd.Timedelta(days=1) - pd.Timedelta(seconds=1))]
    cur = df.loc[(df.index >= start) & (df.index <= end + pd.Timedelta(days=1) - pd.Timedelta(seconds=1))]
    if cur.empty:
        return pd.DataFrame(columns=["date","appliance","energy_kwh","expected_kwh","pct_above","severity"])
    rows = []
    for a in APPLIANCES:
        if a not in hist.columns:
            continue
        daily_hist = hist[a].resample("D").sum().fillna(0.0)
        daily_cur = cur[a].resample("D").sum().fillna(0.0)
        if len(daily_hist) < 10:
            continue
        X = daily_hist.values.reshape(-1, 1)
        model = IsolationForest(n_estimators=100, contamination=contamination, random_state=42)
        model.fit(X)
        preds = model.predict(daily_cur.values.reshape(-1, 1))  # -1 anomaly
        baseline = float(np.median(daily_hist.values))
        for day, val, p in zip(daily_cur.index, daily_cur.values, preds):
            pct = ((float(val) - baseline) / baseline * 100.0) if baseline > 0 else 0.0
            if p == -1 or pct >= moderate_pct:
                if float(val) <= 0.02:
                    continue
                rows.append({
                    "date": pd.Timestamp(day),
                    "appliance": a,
                    "energy_kwh": round(float(val), 3),
                    "expected_kwh": round(baseline, 3),
                    "pct_above": round(max(pct, 0.0), 1),
                    "severity": _severity(max(pct, moderate_pct), moderate_pct, high_pct),
                })
    out = pd.DataFrame(rows)
    if not out.empty:
        out = out.sort_values(["date","pct_above"], ascending=[False, False]).drop_duplicates(["date","appliance"]).reset_index(drop=True)
    return out


def detect_from_labels(df: pd.DataFrame, start, end) -> pd.DataFrame:
    """Use dataset-provided Anomaly_Flag / Anomaly_Appliance labels."""
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    cur = df.loc[(df.index >= start) & (df.index <= end + pd.Timedelta(days=1) - pd.Timedelta(seconds=1))]
    if cur.empty or "Anomaly_Flag" not in cur.columns:
        return pd.DataFrame(columns=["date","appliance","energy_kwh","expected_kwh","pct_above","severity"])
    flagged = cur[cur["Anomaly_Flag"] == 1].copy()
    if flagged.empty:
        return pd.DataFrame(columns=["date","appliance","energy_kwh","expected_kwh","pct_above","severity"])
    app_col = "Anomaly_Appliance" if "Anomaly_Appliance" in flagged.columns else None
    rows = []
    if app_col:
        flagged["_date"] = flagged.index.date
        for (d, app), g in flagged.groupby(["_date", app_col]):
            name = str(app).strip()
            if not name or name.lower() == "nan":
                continue
            rows.append({"date": pd.Timestamp(d), "appliance": name, "energy_kwh": round(float(g["Total"].sum()), 3),
                         "expected_kwh": 0.0, "pct_above": 0.0, "severity": "High"})
    else:
        flagged["_date"] = flagged.index.date
        for d, g in flagged.groupby("_date"):
            rows.append({"date": pd.Timestamp(d), "appliance": "Household", "energy_kwh": round(float(g["Total"].sum()), 3),
                         "expected_kwh": 0.0, "pct_above": 0.0, "severity": "High"})
    return pd.DataFrame(rows).sort_values("date", ascending=False).reset_index(drop=True)


DETECTORS = {
    "Sklearn Isolation Forest": detect_sklearn_isolation_forest,
    "Rolling median (rule-based)": detect_rolling_median,
    "Dataset labels (ground truth)": detect_from_labels,
}

def detect(name: str, df: pd.DataFrame, start, end, **kwargs) -> pd.DataFrame:
    fn = DETECTORS.get(name, detect_sklearn_isolation_forest)
    if fn is detect_from_labels:
        return fn(df, start, end)
    return fn(df, start, end, **kwargs)
