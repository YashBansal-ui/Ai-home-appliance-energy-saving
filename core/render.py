"""Shows whatever a Lab function returns (table / chart / figure / several results)."""
import io
import pandas as pd
import streamlit as st
from . import charts


def fig_to_png(fig) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, bbox_inches="tight")
    return buf.getvalue()


def show_result(res, key: str):
    if hasattr(res, "savefig"):                                   # matplotlib figure
        st.pyplot(res)
        st.download_button("⬇ Download PNG", fig_to_png(res), f"{key}.png", "image/png", key=f"{key}_png")
        return
    if isinstance(res, (tuple, list)):                            # several results (e.g. weekly analysis)
        for i, item in enumerate(res):
            st.markdown(f"**Result {i + 1}**")
            show_result(item, f"{key}_{i}")
        return
    if isinstance(res, dict):
        if res and all(isinstance(v, (pd.DataFrame, pd.Series)) for v in res.values()):
            for name, item in res.items():
                st.markdown(f"**{name}**")
                show_result(item, f"{key}_{name}")
            return
        res = pd.Series(res).to_frame("value")
    if isinstance(res, pd.Series):
        res = res.to_frame(res.name or "value")
    if not isinstance(res, pd.DataFrame):
        st.write(res)
        return
    num = res.select_dtypes("number")
    square = res.shape[0] == res.shape[1] and res.shape[0] > 2 and list(res.index) == list(res.columns)
    guess = 3 if square else 2 if len(res) <= 40 else 0
    view = st.radio("View", ["Table", "Line", "Bar", "Heatmap"], index=guess, horizontal=True, key=f"{key}_view")
    if view == "Table" or num.empty:
        st.dataframe(res, width="stretch")
    elif view == "Line":
        st.plotly_chart(charts.line_multi(num.iloc[:, :12]), width="stretch")
    elif view == "Bar":
        col = st.selectbox("Column", list(num.columns), key=f"{key}_col")
        st.plotly_chart(charts.bar_series(num[col].head(40)), width="stretch")
    else:
        st.plotly_chart(charts.heat(num, diverging=square), width="stretch")
    st.download_button("⬇ Download CSV", res.to_csv().encode(), f"{key}.csv", "text/csv", key=f"{key}_csv")
