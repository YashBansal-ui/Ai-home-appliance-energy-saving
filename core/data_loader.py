"""Load CSV/XLSX energy data and normalise to the Wattwise canonical schema.

Canonical output:
  - DatetimeIndex named "timestamp" (sorted, deduplicated)
  - one numeric kWh column per canonical appliance (missing -> 0.0)
  - "Total" = sum of appliance columns (kWh)
  - optional metadata columns preserved: Anomaly_Flag, Anomaly_Appliance

Supports:
  - The bundled synthetic 2025 xlsx (Month/day-of-week/hour 1-24/minute 0|1/Date day-of-month, watts per 30 min)
  - Generic CSV/XLSX with a timestamp column and energy/power columns
"""
from __future__ import annotations

import io
import re
from pathlib import Path

import numpy as np
import pandas as pd

from .config import ALIASES, APPLIANCES, SAMPLE_PATH, TIME_KEYS, TOTAL_KEYS

# columns we never treat as appliance readings
_META = {"reading_id", "readingid", "id", "index", "month", "day", "hour", "minute", "date",
         "anomaly_flag", "anomalyflag", "anomaly_appliance", "anomalyappliance", "year"}


def _key(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(name).strip().lower())


def _find_col(cols: list[str], candidates: set[str] | list[str]) -> str | None:
    keys = {_key(c) for c in candidates}
    for c in cols:
        if _key(c) in keys:
            return c
    return None


def _match_appliance(col: str) -> str | None:
    k = _key(col)
    if k in _META or k in TOTAL_KEYS:
        return None
    # direct alias
    if k in ALIASES:
        return ALIASES[k]
    # prefix match for things like "Fan 2", "Light 10", "fan_3"
    for alias, canon in ALIASES.items():
        if k == alias or k.startswith(alias):
            # avoid "total" matching oddly; alias must be a real token prefix
            rest = k[len(alias):]
            if rest == "" or rest.isdigit() or rest in ("1","2","3","4","5","6","7","8","9","10","11","12"):
                return canon
    # heuristic contains for long names like the PC column
    if "pc" in k or "computer" in k or "laptop" in k:
        return "Others"
    if "purif" in k:
        return "Others"
    if "router" in k or "wifi" in k:
        return "Others"
    if "induction" in k or "cook" in k or "stove" in k:
        return "Others"
    if "motor" in k or "pump" in k:
        return "Others"
    if "mixer" in k or "grinder" in k:
        return "Others"
    if "airfry" in k:
        return "Others"
    return None


def _read_any(source) -> pd.DataFrame:
    """Read CSV or Excel from a path or uploaded file-like object."""
    if isinstance(source, (str, Path)):
        p = Path(source)
        if p.suffix.lower() in (".xlsx", ".xls"):
            # prefer the main data sheet if present
            xl = pd.ExcelFile(p)
            sheet = "Power Usage 2025" if "Power Usage 2025" in xl.sheet_names else xl.sheet_names[0]
            return pd.read_excel(p, sheet_name=sheet)
        return pd.read_csv(p)
    # file-like (Streamlit UploadedFile)
    name = getattr(source, "name", "upload.csv").lower()
    data = source.read()
    if isinstance(data, str):
        data = data.encode("utf-8")
    bio = io.BytesIO(data)
    if name.endswith((".xlsx", ".xls")):
        xl = pd.ExcelFile(bio)
        sheet = "Power Usage 2025" if "Power Usage 2025" in xl.sheet_names else xl.sheet_names[0]
        return pd.read_excel(io.BytesIO(data), sheet_name=sheet)
    # try csv; fall back to excel
    try:
        return pd.read_csv(io.BytesIO(data))
    except Exception:
        return pd.read_excel(io.BytesIO(data))


def _build_timestamp(df: pd.DataFrame) -> pd.Series | None:
    cols = list(df.columns)
    # direct timestamp column (skip small numeric day-of-month columns)
    for cand in TIME_KEYS:
        c = _find_col(cols, [cand])
        if c is not None:
            vals = pd.to_numeric(df[c], errors="coerce")
            if vals.notna().mean() > 0.9 and vals.max() <= 31 and vals.min() >= 0:
                continue
            ts = pd.to_datetime(df[c], errors="coerce")
            if ts.notna().mean() > 0.5:
                return ts
    # synthetic schema: Month, Date (day-of-month), hour (1-24), minute (0/1)
    col_month = _find_col(cols, ["month"])
    col_dom = _find_col(cols, ["date"])  # in this dataset Date = day of month
    col_hour = _find_col(cols, ["hour"])
    col_min = _find_col(cols, ["minute"])
    if all(c is not None for c in [col_month, col_dom, col_hour, col_min]):
        year = 2025
        month = pd.to_numeric(df[col_month], errors="coerce")
        dom = pd.to_numeric(df[col_dom], errors="coerce")
        hour = pd.to_numeric(df[col_hour], errors="coerce").fillna(1) - 1  # 1->00:00
        minute = pd.to_numeric(df[col_min], errors="coerce").fillna(0) * 30  # 0->:00,1->:30
        ts = pd.to_datetime(dict(year=year, month=month, day=dom, hour=hour, minute=minute), errors="coerce")
        if ts.notna().mean() > 0.5:
            return ts
    return None


def _is_watts(df: pd.DataFrame, appliance_cols: list[str]) -> bool:
    """Heuristic: this dataset stores watts (values like 2000). kWh per 30min would be < 5."""
    if not appliance_cols:
        return False
    sample = df[appliance_cols].apply(pd.to_numeric, errors="coerce")
    mx = sample.quantile(0.99).max()
    # if 99th percentile > 20, almost certainly watts (or Wh) not kWh
    return bool(mx > 20)


def normalize(df: pd.DataFrame, source_name: str = "data") -> tuple[pd.DataFrame, dict]:
    """Return (canonical_df, report)."""
    report = {"source": source_name, "rows_in": len(df), "notes": []}
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]

    ts = _build_timestamp(df)
    if ts is None:
        # fallback: synthetic hourly index
        ts = pd.date_range("2025-01-01", periods=len(df), freq="30min")
        report["notes"].append("No timestamp column found; generated a 30-min index starting 2025-01-01.")

    df["_ts"] = ts
    df = df.dropna(subset=["_ts"]).sort_values("_ts")
    df = df[~df["_ts"].duplicated(keep="last")]

    # identify appliance columns and group to canonical names
    groups: dict[str, list[str]] = {a: [] for a in APPLIANCES}
    for c in df.columns:
        if c == "_ts":
            continue
        canon = _match_appliance(c)
        if canon:
            groups[canon].append(c)

    # detect units (watts vs kwh)
    used_cols = [c for cols in groups.values() for c in cols]
    watts = _is_watts(df, used_cols)
    factor = (0.5 / 1000.0) if watts else 1.0  # 30-min interval: W * 0.5h / 1000 = kWh
    if watts:
        report["notes"].append("Values detected as watts (30-min average) and converted to kWh.")
    else:
        report["notes"].append("Values treated as kWh (no watt-scale detected).")

    out = pd.DataFrame(index=pd.DatetimeIndex(df["_ts"], name="timestamp"))
    for appliance, cols in groups.items():
        if cols:
            vals = df[cols].apply(pd.to_numeric, errors="coerce").fillna(0.0).sum(axis=1)
            out[appliance] = (vals * factor).values
        else:
            out[appliance] = 0.0

    # if nothing mapped, try a total column
    if not used_cols:
        total_col = _find_col(list(df.columns), TOTAL_KEYS)
        if total_col is not None:
            vals = pd.to_numeric(df[total_col], errors="coerce").fillna(0.0) * factor
            out["Others"] = vals.values
            report["notes"].append(f"No per-appliance columns mapped; used '{total_col}' as Others/Total.")
        else:
            report["notes"].append("No appliance columns recognized; all zeros.")

    out["Total"] = out[APPLIANCES].sum(axis=1)

    # carry anomaly metadata if present
    flag_col = _find_col(list(df.columns), ["anomaly_flag", "anomalyflag"])
    app_col = _find_col(list(df.columns), ["anomaly_appliance", "anomalyappliance"])
    if flag_col is not None:
        out["Anomaly_Flag"] = pd.to_numeric(df[flag_col], errors="coerce").fillna(0).astype(int).values
    if app_col is not None:
        out["Anomaly_Appliance"] = df[app_col].astype(str).replace({"nan": ""}).values

    report["rows_out"] = len(out)
    report["mapped"] = {a: cols for a, cols in groups.items() if cols}
    report["watts_converted"] = watts
    report["start"] = str(out.index.min()) if len(out) else None
    report["end"] = str(out.index.max()) if len(out) else None
    return out, report


def load_source(source=None, source_name: str | None = None) -> tuple[pd.DataFrame, dict]:
    """Load from path/uploaded file/None(default sample)."""
    if source is None:
        source = SAMPLE_PATH
        source_name = source_name or SAMPLE_PATH.name
    else:
        source_name = source_name or getattr(source, "name", "uploaded")
    raw = _read_any(source)
    return normalize(raw, source_name=source_name)


def load_default() -> tuple[pd.DataFrame, dict]:
    return load_source(None)
