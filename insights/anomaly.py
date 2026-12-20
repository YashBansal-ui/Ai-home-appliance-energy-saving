"""
ANOMALY DETECTION (reading level, 30-min power in W)

detect(raw, apps)    -> baseline detector: robust z-score of each appliance's *active* readings.
                        >>> replace with IsolationForest / autoencoder / ... keep the same output columns <<<
labelled(raw, apps)  -> anomalies already marked in the file (Anomaly_Flag / Anomaly_Appliance) – only if the file has them
evaluate(det, lab)   -> precision / recall / F1 of a detector against those labels

Output columns: timestamp, appliance, power_w, typical_w, x_typical, severity, source
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from core.config import ANOMALY_HIGH_X, ANOMALY_K, ANOMALY_MODERATE_X

COLS = ["timestamp", "appliance", "power_w", "typical_w", "x_typical", "severity", "source"]


def severity(x):
    return "High" if x >= ANOMALY_HIGH_X else "Moderate" if x >= ANOMALY_MODERATE_X else "Low"


def _resolve(name, apps):
    """Map a label like 'PC' or 'Geaser' to a real column name."""
    if name in apps:
        return name
    low = str(name).strip().lower()
    return next((a for a in apps if a.lower() == low or a.lower().startswith(low)), None)


def detect(raw: pd.DataFrame, apps: list, k: float = ANOMALY_K) -> pd.DataFrame:
    frames = []
    for a in apps:
        s, active = raw[a], raw[a] > 0
        if active.sum() < 30:
            continue
        med = float(s[active].median())
        mad = max(float((s[active] - med).abs().median()) * 1.4826, 0.05 * med, 1e-9)
        hit = active & ((s - med) / mad > k)
        if hit.any():
            x = s[hit] / med
            frames.append(pd.DataFrame({"timestamp": raw.loc[hit, "timestamp"], "appliance": a, "power_w": s[hit],
                                        "typical_w": med, "x_typical": x,
                                        "severity": [severity(v) for v in x], "source": "model"}))
    if not frames:
        return pd.DataFrame(columns=COLS)
    return pd.concat(frames).sort_values("timestamp", ascending=False).reset_index(drop=True)


def labelled(raw: pd.DataFrame, apps: list) -> pd.DataFrame:
    if "Anomaly_Flag" not in raw.columns:
        return pd.DataFrame(columns=COLS)
    typical = {a: float(raw.loc[raw[a] > 0, a].median()) if (raw[a] > 0).any() else 0.0 for a in apps}
    rows = []
    for _, r in raw[raw["Anomaly_Flag"] == 1].iterrows():
        a = _resolve(r["Anomaly_Appliance"], apps)
        if a is None:
            continue
        x = r[a] / typical[a] if typical[a] else np.nan
        rows.append((r["timestamp"], a, float(r[a]), typical[a], x, severity(x), "label"))
    return pd.DataFrame(rows, columns=COLS).sort_values("timestamp", ascending=False).reset_index(drop=True)


def evaluate(det: pd.DataFrame, lab: pd.DataFrame) -> dict:
    d, t = set(zip(det.timestamp, det.appliance)), set(zip(lab.timestamp, lab.appliance))
    tp = len(d & t)
    p, r = (tp / len(d) if d else 0.0), (tp / len(t) if t else 0.0)
    return {"detected": len(d), "labelled": len(t), "true_positives": tp, "precision": p, "recall": r,
            "f1": 2 * p * r / (p + r) if p + r else 0.0}
