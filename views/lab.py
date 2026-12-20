import inspect
import streamlit as st
from core import metrics, registry
from core.render import show_result
from core.state import get_dataset, header

ds = get_dataset()
s, e, ps, pe = header("Analysis Lab", "Run any function from analysis/ or my_functions/ on the selected period.", ds.hourly)

if st.button("🔄 Rescan functions"):
    registry.discover()
reg = registry.REGISTRY
if not reg:
    st.info("No functions found.")
    st.stop()

label = st.selectbox("Function", list(reg))
fn = reg[label]
params = list(inspect.signature(fn).parameters.values())
raw = metrics.slice_raw(ds.raw, s, e)
st.caption(f"`data` = {len(raw):,} readings from {s:%d %b} to {e:%d %b} (appliance columns in W, plus timestamp, Total_Power_W, Energy_kWh).")
with st.expander("Source code"):
    try:
        st.code(inspect.getsource(fn), language="python")
    except OSError:
        st.caption("Source not available.")

args = [raw]
if len(params) > 1:
    if params[1].name == "appliance_columns":
        top = list(raw[ds.appliances].mean().sort_values(ascending=False).index)
        args.append(st.multiselect("appliance_columns", ds.appliances, default=top[:8], key=f"lab_sel_{label}"))
    elif params[1].default is inspect.Parameter.empty:
        st.warning(f"This function needs an extra argument `{params[1].name}` that the Lab cannot provide.")
        st.stop()
try:
    show_result(fn(*args), key=f"lab_{fn.__name__}")
except Exception as ex:
    st.error(f"{type(ex).__name__}: {ex}")
