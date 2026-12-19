"""KPI and aggregation helpers used by views/services."""
from __future__ import annotations
import pandas as pd
import numpy as np
from core.config import APPLIANCES


def filter_range(df: pd.DataFrame, start, end) -> pd.DataFrame:
    if df is None or df.empty:
        return df
    start = pd.Timestamp(start)
    end = pd.Timestamp(end) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)
    return df.loc[(df.index >= start) & (df.index <= end)]


def previous_period(start, end):
    """Same-length previous window ending just before `start`."""
    start = pd.Timestamp(start).normalize()
    end = pd.Timestamp(end).normalize()
    n_days = max((end - start).days + 1, 1)
    prev_end = start - pd.Timedelta(seconds=1)  # last instant before current window
    prev_start = (prev_end - pd.Timedelta(days=n_days - 1)).normalize()
    return prev_start, prev_end


def kpis(df: pd.DataFrame, start, end, tariff: float) -> dict:
    cur = filter_range(df, start, end)
    ps, pe = previous_period(start, end)
    prev = filter_range(df, ps, pe)
    total = float(cur["Total"].sum()) if len(cur) else 0.0
    prev_total = float(prev["Total"].sum()) if len(prev) else 0.0
    days = max((pd.Timestamp(end) - pd.Timestamp(start)).days + 1, 1)
    prev_days = max((pd.Timestamp(pe) - pd.Timestamp(ps)).days + 1, 1)
    avg_daily = total / days
    prev_avg = prev_total / prev_days
    # peak day
    daily = cur["Total"].resample("D").sum() if len(cur) else pd.Series(dtype=float)
    peak_day = daily.idxmax().strftime("%d %b") if len(daily) else "-"
    peak_val = float(daily.max()) if len(daily) else 0.0
    # top appliance
    app_sums = {a: float(cur[a].sum()) for a in APPLIANCES if a in cur}
    top_app = max(app_sums, key=app_sums.get) if app_sums and max(app_sums.values()) > 0 else "-"
    return {
        "total": total,
        "prev_total": prev_total,
        "bill": total * tariff,
        "prev_bill": prev_total * tariff,
        "avg_daily": avg_daily,
        "prev_avg_daily": prev_avg,
        "peak_day": peak_day,
        "peak_val": peak_val,
        "top_appliance": top_app,
        "days": days,
    }


def pct_change(cur: float, prev: float) -> float | None:
    if prev == 0:
        return None if cur == 0 else 100.0
    return (cur - prev) / prev * 100.0


def daily_totals(df: pd.DataFrame, start, end) -> pd.Series:
    cur = filter_range(df, start, end)
    if cur.empty:
        return pd.Series(dtype=float)
    return cur["Total"].resample("D").sum()


def monthly_totals(df: pd.DataFrame, start, end) -> pd.Series:
    cur = filter_range(df, start, end)
    if cur.empty:
        return pd.Series(dtype=float)
    s = cur["Total"].resample("MS").sum()
    s.index = s.index.strftime("%b %Y")
    return s


def weekly_totals(df: pd.DataFrame, start, end) -> pd.Series:
    cur = filter_range(df, start, end)
    if cur.empty:
        return pd.Series(dtype=float)
    s = cur["Total"].resample("W-MON").sum()
    s.index = [f"Wk {i+1}" for i in range(len(s))]
    return s


def appliance_table(df: pd.DataFrame, start, end, tariff: float) -> pd.DataFrame:
    cur = filter_range(df, start, end)
    ps, pe = previous_period(start, end)
    prev = filter_range(df, ps, pe)
    rows = []
    total = float(cur["Total"].sum()) if len(cur) else 0.0
    for a in APPLIANCES:
        if a not in cur.columns:
            continue
        kwh = float(cur[a].sum())
        pkwh = float(prev[a].sum()) if a in prev.columns else 0.0
        if kwh == 0 and pkwh == 0:
            continue
        rows.append({
            "Appliance": a,
            "Energy (kWh)": round(kwh, 3),
            "Share (%)": round((kwh / total * 100) if total else 0.0, 2),
            "Previous (kWh)": round(pkwh, 3),
            "Change (%)": round(((kwh - pkwh) / pkwh * 100) if pkwh else (100.0 if kwh else 0.0), 2),
            "Cost (INR)": round(kwh * tariff, 2),
        })
    out = pd.DataFrame(rows)
    if not out.empty:
        out = out.sort_values("Energy (kWh)", ascending=False).reset_index(drop=True)
    return out


def hourly_heatmap(df: pd.DataFrame, start, end) -> pd.DataFrame:
    """rows=hour 0-23, cols=day name Mon..Sun, values=avg kWh."""
    cur = filter_range(df, start, end)
    if cur.empty:
        return pd.DataFrame()
    tmp = cur[["Total"]].copy()
    tmp["hour"] = tmp.index.hour
    tmp["dow"] = tmp.index.day_name()
    pivot = tmp.pivot_table(index="hour", columns="dow", values="Total", aggfunc="mean").fillna(0)
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    pivot = pivot.reindex(columns=[c for c in order if c in pivot.columns])
    pivot = pivot.reindex(range(0, 24), fill_value=0)
    return pivot


def recent_alerts_from_data(df: pd.DataFrame, start, end, limit: int = 10) -> pd.DataFrame:
    """Use Anomaly_Flag/Anomaly_Appliance from the dataset if present."""
    cur = filter_range(df, start, end)
    if cur.empty or "Anomaly_Flag" not in cur.columns:
        return pd.DataFrame()
    flagged = cur[cur["Anomaly_Flag"] == 1].copy()
    if flagged.empty:
        return pd.DataFrame()
    # aggregate by day+appliance
    flagged["date"] = flagged.index.date
    app_col = "Anomaly_Appliance" if "Anomaly_Appliance" in flagged.columns else None
    rows = []
    if app_col:
        for (d, app), g in flagged.groupby(["date", app_col]):
            if not str(app).strip() or str(app).lower() == "nan":
                continue
            rows.append({"date": pd.Timestamp(d), "appliance": str(app), "count": len(g),
                         "energy_kwh": float(g["Total"].sum())})
    else:
        for d, g in flagged.groupby("date"):
            rows.append({"date": pd.Timestamp(d), "appliance": "Household", "count": len(g),
                         "energy_kwh": float(g["Total"].sum())})
    out = pd.DataFrame(rows).sort_values("date", ascending=False).head(limit)
    return out
