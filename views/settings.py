import streamlit as st
from core import settings
from core.theme import page_title

page_title("Settings", "The electricity tariff is used for every ₹ figure in the website.")

cfg = settings.load()
with st.container(border=True):
    st.subheader("Tariff")
    with st.form("tariff_form"):
        new_tariff = st.number_input("Tariff (₹ per kWh)", min_value=0.0, max_value=100.0, value=float(cfg["tariff"]), step=0.25)
        if st.form_submit_button("Save tariff", type="primary"):
            cfg["tariff"] = float(new_tariff)
            settings.save(cfg)
            st.success(f"Tariff saved: ₹{new_tariff:.2f} per kWh.")
    st.caption(f"Example: 100 kWh costs ₹{100 * float(cfg['tariff']):,.0f} at the current tariff.")
