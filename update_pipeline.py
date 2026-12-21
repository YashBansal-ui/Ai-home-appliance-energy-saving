"""
THE "UPDATE" BUTTON RUNS THIS FILE'S STEPS, one after another.

Right now it calls each of your scripts individually: the four model scripts (each reads
prediction/DATASET/power_data.csv, retrains, and rewrites its own output.pkl) and then the four
anomaly scripts of the Recommendation module (each rewrites its anomaly CSV).
When your single "run everything" module is ready, replace STEPS with one entry that calls it.

Each step:  id, name, cmd (arguments after "python", relative to this folder), default (ticked in the UI)
"""
from __future__ import annotations
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def script(folder: str, filename: str) -> str:
    """Path of `filename` somewhere inside `folder` (relative to this file). Survives folder renames."""
    hits = sorted((ROOT / folder).rglob(filename))
    return hits[0].relative_to(ROOT).as_posix() if hits else f"{folder}/{filename}"

STEPS = [
    {"id": "daily_household",   "name": "Daily household model",     "default": True,
     "cmd": ["prediction/Daily_prediction/model_daily.py"]},
    {"id": "hourly_household",  "name": "Hourly household model",    "default": True,
     "cmd": ["prediction/Hourly_prediction/model_hourly.py"]},
    {"id": "daily_appliances",  "name": "Daily appliance models",    "default": True,
     "cmd": ["prediction/Appliance_prediction/Daily_appl/daily_appliance.py"]},
    {"id": "hourly_appliances", "name": "Hourly appliance models",   "default": True,
     "cmd": ["prediction/Appliance_prediction/hourly_appl/hourly_appliance.py"]},
    # anomaly scripts of the Recommendation module (the predicted ones read the model outputs above, so they come after them)
    {"id": "anom_hist_household", "name": "Historical anomalies – household",  "default": True,
     "cmd": [script("Recommendation", "daily_anomly.py")]},
    {"id": "anom_hist_appliance", "name": "Historical anomalies – appliances", "default": True,
     "cmd": [script("Recommendation", "Appliance_anomly.py")]},
    {"id": "anom_pred_household", "name": "Predicted anomalies – household",   "default": True,
     "cmd": [script("Recommendation", "predicted_daily.py")]},
    {"id": "anom_pred_appliance", "name": "Predicted anomalies – appliances",  "default": True,
     "cmd": [script("Recommendation", "predicted_appliance.py")]},
    {"id": "analysis_export",   "name": "Export analysis files (CSV + PNG)", "default": False,
     "cmd": ["-m", "analysis.run_analysis"]},
]


def run_step(step: dict, timeout: int = 3600) -> dict:
    """Runs one step in its own Python process. Returns {name, ok, seconds, log}."""
    start = time.time()
    try:
        proc = subprocess.run([sys.executable, *step["cmd"]], cwd=ROOT, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout)
        ok, log = proc.returncode == 0, (proc.stdout or "") + (proc.stderr or "")
    except subprocess.TimeoutExpired:
        ok, log = False, f"Timed out after {timeout} s"
    return {"id": step["id"], "name": step["name"], "ok": ok, "seconds": time.time() - start, "log": log[-6000:]}


def run_all(step_ids=None, on_step_start=None, on_step_done=None) -> list[dict]:
    """Runs the chosen steps in order (all default steps if step_ids is None). Stops at the first failure."""
    chosen = [s for s in STEPS if (s["id"] in step_ids if step_ids is not None else s["default"])]
    results = []
    for step in chosen:
        if on_step_start:
            on_step_start(step)
        result = run_step(step)
        results.append(result)
        if on_step_done:
            on_step_done(step, result)
        if not result["ok"]:
            break
    return results


if __name__ == "__main__":                       # python update_pipeline.py  -> runs the default steps in the terminal
    for r in run_all(on_step_start=lambda s: print("Running:", s["name"], "...", flush=True)):
        print(("OK  " if r["ok"] else "FAIL"), r["name"], f"{r['seconds']:.0f}s")
        if not r["ok"]:
            print(r["log"])
