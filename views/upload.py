import shutil
from datetime import datetime
import pandas as pd
import streamlit as st

import update_pipeline
from core import data as data_tools
from core import forecasts
from core import recommendations as rc
from core.config import DATA_PATH
from core.state import clear_caches, get_dataset
from core.theme import page_title

ds = get_dataset()
page_title("Data Upload", "Replace the main data file, then update the predictions with your models.")

# ================================================================= 1. current data
with st.container(border=True):
    st.subheader("1. Current data")
    st.write(f"**{DATA_PATH.name}** — {len(ds.raw):,} readings, {len(ds.appliances)} appliances, "
             f"{ds.raw.timestamp.min():%d %b %Y} → {ds.raw.timestamp.max():%d %b %Y}. "
             f"File saved {datetime.fromtimestamp(DATA_PATH.stat().st_mtime):%d %b %Y, %H:%M}.")
    st.caption(f"Path: `{DATA_PATH}`")

# ================================================================= 2. upload new data
with st.container(border=True):
    st.subheader("2. Upload new data (optional)")
    st.caption("Same layout as power_data.csv: Year, Month, Date, day, hour (1–24), minute (0/1) and one column per appliance in W. "
               "The old file is backed up first.")
    f = st.file_uploader("CSV / Excel file", type=["csv", "xls", "xlsx"])
    if f:
        new_df = data_tools.read_upload(f)
        st.dataframe(new_df.head(15), width="stretch")
        rep = data_tools.validate_upload(new_df)
        st.write(f"**{len(new_df):,}** rows · **{len(rep['appliances'])}** appliance columns")
        for level, msg in rep["issues"]:
            (st.error if level == "error" else st.warning)(msg)
        if rep["ok"] and st.button("Save as the main data file", type="primary"):
            backup_dir = DATA_PATH.parent / "backup"
            backup_dir.mkdir(exist_ok=True)
            shutil.copy(DATA_PATH, backup_dir / f"power_data_{datetime.now():%Y%m%d_%H%M%S}.csv")
            new_df.to_csv(DATA_PATH, index=False)
            clear_caches()
            st.success("Saved. Now run step 3 so the predictions use the new data.")
            st.rerun()

# ================================================================= 3. update models
with st.container(border=True):
    st.subheader("3. Update predictions")
    if forecasts.is_stale() or rc.is_stale():
        st.warning("The predictions or anomaly files are older than the data file – run the update.")
    st.caption("Runs your model scripts one after another (see `update_pipeline.py`). Training the hourly appliance models takes the longest.")

    chosen = [s["id"] for s in update_pipeline.STEPS
              if st.checkbox(s["name"], value=s["default"], key=f"step_{s['id']}")]

    if st.button("🔄 Update predictions", type="primary", disabled=not chosen):
        steps = [s for s in update_pipeline.STEPS if s["id"] in chosen]
        bar = st.progress(0.0)
        results = []
        for i, step in enumerate(steps):
            with st.spinner(f"Running: {step['name']} …"):
                result = update_pipeline.run_step(step)
            results.append(result)
            bar.progress((i + 1) / len(steps))
            if not result["ok"]:
                break
        st.session_state["update_results"] = results
        clear_caches()
        st.rerun()

    for r in st.session_state.get("update_results", []):
        icon = "✅" if r["ok"] else "❌"
        with st.expander(f"{icon} {r['name']} — {r['seconds']:.0f} s", expanded=not r["ok"]):
            st.code(r["log"] or "(no output)")

    st.markdown("**Result files**")
    rows = [{"Output": forecasts.LABELS[n], "Last updated": forecasts.updated_at(n)} for n in forecasts.LABELS]
    rows += [{"Output": label, "Last updated": rc.updated_at(path)} for label, path in rc.FILES.items()]
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
