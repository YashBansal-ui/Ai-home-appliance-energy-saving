import plotly.graph_objects as go
from .config import APPLIANCE_COLORS, PALETTE

_LAYOUT = dict(margin=dict(l=10, r=10, t=10, b=10), height=300, paper_bgcolor="rgba(0,0,0,0)",
               plot_bgcolor="rgba(0,0,0,0)", font=dict(color=PALETTE["navy"], size=12),
               legend=dict(orientation="h", y=1.12, x=0))


def _base(fig, h=None):
    fig.update_layout(**_LAYOUT)
    if h:
        fig.update_layout(height=h)
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#E5EAF1", title_text="kWh")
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


def donut(labels, values, total_text, h=280):
    fig = go.Figure(go.Pie(labels=labels, values=values, hole=.7, sort=False,
                           marker=dict(colors=[APPLIANCE_COLORS.get(l, "#94A3B8") for l in labels]),
                           textinfo="none"))
    fig.update_layout(**_LAYOUT)
    fig.update_layout(showlegend=True, legend=dict(orientation="h", y=-0.05))
    fig.update_layout(height=h, annotations=[dict(text=total_text, x=.5, y=.5, showarrow=False, font=dict(size=16, color=PALETTE["navy"]))])
    return fig


def heatmap(m, h=320):
    fig = go.Figure(go.Heatmap(z=m.values, x=list(m.columns), y=[str(i) for i in m.index],
                               colorscale=[[0, "#E6FAF7"], [1, PALETTE["teal"]]], text=m.round(1).values,
                               texttemplate="%{text}", hoverongaps=False))
    fig.update_layout(**_LAYOUT)
    fig.update_layout(height=h)
    fig.update_yaxes(autorange="reversed")
    return fig


def actual_vs_pred(df, h=300):
    fig = go.Figure()
    fig.add_scatter(x=df.index, y=df.actual, name="Recorded usage", line=dict(color=PALETTE["grey"], dash="dot"))
    fig.add_scatter(x=df.index, y=df.predicted, name="Model prediction", mode="lines+markers", line=dict(color=PALETTE["teal"], width=2))
    return _base(fig, h)


def hbar(names, values, h=300):
    fig = go.Figure(go.Bar(x=values, y=names, orientation="h", marker_color=[APPLIANCE_COLORS.get(n, "#94A3B8") for n in names]))
    fig.update_layout(**_LAYOUT)
    fig.update_layout(height=h)
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(title_text="kWh", gridcolor="#E5EAF1")
    return fig
