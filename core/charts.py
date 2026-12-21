"""Plotly charts for the dashboard pages (line, bar, donut, area, heatmap). Colours come from core/config.py."""
import pandas as pd
import plotly.graph_objects as go
from .config import PALETTE, color_for

_LAYOUT = dict(margin=dict(l=10, r=10, t=10, b=10), height=300, paper_bgcolor="rgba(0,0,0,0)",
               plot_bgcolor="rgba(0,0,0,0)", font=dict(color=PALETTE["navy"], size=12),
               legend=dict(orientation="h", y=1.12, x=0))
_TEAL_SCALE = [[0, "#E6FAF7"], [1, PALETTE["teal"]]]


def _base(fig, h=None, ytitle="kWh"):
    fig.update_layout(**_LAYOUT)
    if h:
        fig.update_layout(height=h)
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#E5EAF1", title_text=ytitle)
    return fig


def area_trend(cur, prev=None, h=300):
    fig = go.Figure()
    fig.add_scatter(x=cur.index, y=cur.values, name="Current period", mode="lines+markers",
                    line=dict(color=PALETTE["teal"], width=2), fill="tozeroy", fillcolor="rgba(20,184,166,.15)")
    if prev is not None and len(prev):
        fig.add_scatter(x=cur.index[:len(prev)], y=prev.values[:len(cur)], name="Previous period",
                        line=dict(color=PALETTE["grey"], dash="dot"))
    return _base(fig, h)


def bar_compare(cur, prev=None, h=300):
    fig = go.Figure()
    fig.add_bar(x=cur.index, y=cur.values, name="Selected period", marker_color=PALETTE["teal"])
    if prev is not None and len(prev):
        fig.add_bar(x=cur.index[:len(prev)], y=prev.values[:len(cur)], name="Previous period", marker_color=PALETTE["grey"])
    fig.update_layout(barmode="group")
    return _base(fig, h)


def donut(labels, values, total_text, h=300, keep=7):
    s = pd.Series(list(values), index=list(labels)).sort_values(ascending=False)
    if len(s) > keep + 1:                                   # many appliances -> top 7 + "Others"
        s = pd.concat([s.iloc[:keep], pd.Series({"Others": s.iloc[keep:].sum()})])
    fig = go.Figure(go.Pie(labels=list(s.index), values=list(s.values), hole=.7, sort=False, textinfo="none",
                           marker=dict(colors=[color_for(l) for l in s.index])))
    fig.update_layout(**_LAYOUT)
    fig.update_layout(height=h, showlegend=True, legend=dict(orientation="h", y=-0.05),
                      annotations=[dict(text=total_text, x=.5, y=.5, showarrow=False, font=dict(size=16, color=PALETTE["navy"]))])
    return fig


def heatmap(m, h=320):
    fig = go.Figure(go.Heatmap(z=m.values, x=list(m.columns), y=[str(i) for i in m.index], colorscale=_TEAL_SCALE,
                               text=m.round(1).values, texttemplate="%{text}", hoverongaps=False))
    fig.update_layout(**_LAYOUT)
    fig.update_layout(height=h)
    fig.update_yaxes(autorange="reversed")
    return fig


def heat(m: pd.DataFrame, diverging=False, h=None):
    """Generic matrix heatmap (correlations etc.)."""
    scale = [[0, "#EF4444"], [.5, "#FFFFFF"], [1, PALETTE["teal"]]] if diverging else _TEAL_SCALE
    kw = dict(zmin=-1, zmax=1) if diverging else {}
    fig = go.Figure(go.Heatmap(z=m.values, x=[str(c) for c in m.columns], y=[str(i) for i in m.index], colorscale=scale, **kw))
    fig.update_layout(**_LAYOUT)
    fig.update_layout(height=h or max(320, 22 * len(m)))
    fig.update_yaxes(autorange="reversed")
    return fig


def line_multi(df: pd.DataFrame, h=340, ytitle="W"):
    fig = go.Figure()
    for c in df.columns:
        fig.add_scatter(x=df.index, y=df[c], name=str(c), mode="lines", line=dict(color=color_for(str(c))))
    return _base(fig, h, ytitle)


def bar_series(s: pd.Series, h=320, ytitle=""):
    fig = go.Figure(go.Bar(x=[str(i) for i in s.index], y=s.values, marker_color=[color_for(str(i)) for i in s.index]))
    return _base(fig, h, ytitle)


def hbar(names, values, h=300):
    fig = go.Figure(go.Bar(x=list(values), y=list(names), orientation="h", marker_color=[color_for(n) for n in names]))
    fig.update_layout(**_LAYOUT)
    fig.update_layout(height=h)
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(title_text="kWh", gridcolor="#E5EAF1")
    return fig


# ------------------------------------------------------------------ forecast charts
def actual_vs_pred(df: pd.DataFrame, models: list, main=None, h=320):
    """df has an 'Actual' column plus one column per model (test_predictions from your output.pkl)."""
    fig = go.Figure()
    fig.add_scatter(x=df.index, y=df["Actual"], name="Recorded usage", line=dict(color=PALETTE["grey"], width=2))
    for m in models:
        fig.add_scatter(x=df.index, y=df[m], name=m, mode="lines",
                        line=dict(color=PALETTE["teal"] if m == main else None, width=2 if m == main else 1, dash=None if m == main else "dot"))
    return _base(fig, h)


def future_chart(df: pd.DataFrame, main="Ensemble", h=320):
    """df = future_predictions: one column per model. The main model is drawn as a filled line."""
    fig = go.Figure()
    for m in df.columns:
        if m != main:
            fig.add_scatter(x=df.index, y=df[m], name=m, mode="lines", line=dict(width=1, dash="dot"))
    fig.add_scatter(x=df.index, y=df[main], name=main, mode="lines+markers", line=dict(color=PALETTE["teal"], width=2),
                    fill="tozeroy", fillcolor="rgba(20,184,166,.15)")
    return _base(fig, h)


def anomaly_timeline(a: pd.DataFrame, h=300):
    """a = table from core/recommendations.anomalies(): one dot per anomaly (date vs % above normal)."""
    colors = {"Critical": "#B91C1C", "High": PALETTE["danger"], "Medium": PALETTE["warn"], "Low": PALETTE["teal"]}
    fig = go.Figure()
    for level in ["Critical", "High", "Medium", "Low"]:
        g = a[a.Priority == level]
        if g.empty:
            continue
        fig.add_scatter(x=g.Date, y=g.Percentage_Higher, mode="markers", name=level, text=g.Appliance,
                        marker=dict(color=colors[level], size=9),
                        hovertemplate="%{text}<br>%{x|%d %b %Y}<br>%{y:.0f}% above normal<extra></extra>")
    return _base(fig, h, "% above normal")
