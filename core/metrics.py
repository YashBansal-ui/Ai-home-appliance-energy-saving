"""Aggregations and KPIs used by the pages. Pure pandas, no Streamlit."""
from __future__ import annotations
import pandas as pd


def appliance_cols(df):
    return [c for c in df.columns if c != "Total"]


def slice_period(df, s, e):
    """Rows of an hourly frame between two dates (end date included)."""
    return df.loc[s: e + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)]


def slice_raw(raw: pd.DataFrame, s, e) -> pd.DataFrame:
    t = raw["timestamp"]
    return raw[(t >= s) & (t < e + pd.Timedelta(days=1))]


def daily(df): return df.resample("D").sum()
def weekly(df): return df.resample("W-SUN").sum()
def monthly(df): return df.resample("MS").sum()


def pct_change(cur, prev):
    return None if not prev else (cur - prev) / prev * 100


def kpis(df, s, e, ps, pe, tariff: float) -> dict:
    cur, prev = slice_period(df, s, e), slice_period(df, ps, pe)
    total, ptotal = float(cur["Total"].sum()), float(prev["Total"].sum())
    n = (e - s).days + 1
    avg, pavg = total / n, ptotal / n
    return {"total": total, "prev_total": ptotal, "total_delta": pct_change(total, ptotal),
            "bill": total * tariff, "bill_delta": pct_change(total, ptotal),
            "avg_daily": avg, "avg_delta": pct_change(avg, pavg), "days": n}


def appliance_table(df, s, e, ps, pe, tariff) -> pd.DataFrame:
    cur, prev = slice_period(df, s, e), slice_period(df, ps, pe)
    total = cur["Total"].sum()
    rows = []
    for a in appliance_cols(df):
        c, p = float(cur[a].sum()), float(prev[a].sum())
        rows.append({"Appliance": a, "Energy (kWh)": c, "Share (%)": c / total * 100 if total else 0.0,
                     "Previous (kWh)": p, "Est. cost (₹)": c * tariff})
    return pd.DataFrame(rows)


def peak_demand(raw_period: pd.DataFrame):
    """(peak total power in W, timestamp)."""
    if raw_period.empty:
        return 0.0, None
    i = raw_period["Total_Power_W"].idxmax()
    return float(raw_period.loc[i, "Total_Power_W"]), raw_period.loc[i, "timestamp"]


def hourly_heatmap(df, last_n: int = 10):
    """kWh per 2-hour block for the last dates (rows = dates, columns = 00:00 ... 22:00)."""
    labels = [f"{h:02d}:00" for h in range(0, 24, 2)]
    blk = df["Total"].resample("2h").sum()
    m = blk.groupby([blk.index.date, blk.index.hour]).sum().unstack(fill_value=0)
    m.columns = [f"{h:02d}:00" for h in m.columns]
    return m.reindex(columns=labels, fill_value=0).tail(last_n)
