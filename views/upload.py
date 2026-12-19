import streamlit as st
import pandas as pd
from core.data_loader import load_source
from core.state import init_state
from core.theme import footer

st.markdown("<div class='ww-eyebrow'>Data</div>", unsafe_allow_html=True)
st.title("Data Upload")

init_state()

st.markdown("""
Upload a CSV or Excel file with energy readings. The app will normalise it to the canonical schema
(timestamp + appliance kWh columns + Total). 

**Supported formats**
- The bundled synthetic format: `Month, Date(day-of-month), hour(1-24), minute(0/1)` + appliance watt columns.
- Any CSV/XLSX with a timestamp/date column and numeric energy/power columns.
""")

uploaded = st.file_uploader("Upload energy dataset (CSV or XLSX)", type=["csv", "xlsx", "xls"])

col1, col2 = st.columns([1,1])
with col1:
    use_default = st.button("Use bundled sample dataset", use_container_width=True)
with col2:
    clear = st.button("Clear uploaded data", use_container_width=True)

if clear:
    st.session_state["uploaded_df"] = None
    st.session_state["data_source"] = "Bundled sample dataset"
    st.success("Reverted to bundled sample dataset.")

if use_default:
    st.session_state["uploaded_df"] = None
    st.session_state["data_source"] = "Bundled sample dataset"
    st.rerun()

if uploaded is not None:
    try:
        df, report = load_source(uploaded, source_name=uploaded.name)
        st.session_state["uploaded_df"] = df
        st.session_state["data_source"] = uploaded.name
        st.success(f"Loaded {report['rows_out']:,} rows from {uploaded.name}.")

        with st.container(border=True):
            st.subheader("Load report")
            st.write({
                "source": report.get("source"),
                "rows_in": report.get("rows_in"),
                "rows_out": report.get("rows_out"),
                "start": report.get("start"),
                "end": report.get("end"),
                "watts_converted_to_kwh": report.get("watts_converted"),
            })
            if report.get("notes"):
                st.caption("Notes: " + " | ".join(report["notes"]))
            if report.get("mapped"):
                st.caption("Mapped columns:")
                st.json(report["mapped"])

        with st.container(border=True):
            st.subheader("Preview (first 50 rows)")
            st.dataframe(df.head(50), use_container_width=True)

        with st.container(border=True):
            st.subheader("Summary")
            c = st.columns(4)
            with c[0]: st.metric("Rows", f"{len(df):,}")
            with c[1]: st.metric("From", str(df.index.min())[:10] if len(df) else "-")
            with c[2]: st.metric("To", str(df.index.max())[:10] if len(df) else "-")
            with c[3]: st.metric("Total kWh", f"{df['Total'].sum():,.1f}" if len(df) else "0")
    except Exception as e:
        st.error(f"Could not read this file: {e}")
        st.exception(e)
else:
    st.info("No file uploaded. The app is using the bundled sample dataset.")
    # show current data summary
    from core.services import get_data
    df, report = get_data()
    with st.container(border=True):
        st.subheader("Current dataset")
        st.write({
            "source": report.get("source"),
            "rows": report.get("rows_out", len(df)),
            "start": report.get("start"),
            "end": report.get("end"),
        })
        if report.get("notes"):
            st.caption("Notes: " + " | ".join(report["notes"]))

footer("Uploaded data is kept in session memory only (not saved to disk).")
