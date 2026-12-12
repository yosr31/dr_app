"""Plotly figure builders. Every figure takes the active palette so charts follow the theme."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go

FONT = "Inter, system-ui, sans-serif"


def _base(p: dict, height: int = 320, **kw) -> dict:
    d = dict(
        height=height, margin=dict(l=8, r=8, t=28, b=8), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, color=p["muted"], size=12),
        hoverlabel=dict(bgcolor=p["card2"], bordercolor=p["border_strong"], font=dict(family=FONT, color=p["text"], size=12)),
        legend=dict(orientation="h", y=1.12, x=0, font=dict(color=p["muted"])))
    d.update(kw)
    return d


def _axes(fig, p, x=True, y=True):
    if x:
        fig.update_xaxes(gridcolor="rgba(0,0,0,0)", linecolor=p["grid"], zeroline=False, tickfont=dict(color=p["muted"]), automargin=True)
    if y:
        fig.update_yaxes(gridcolor=p["grid"], zeroline=False, tickfont=dict(color=p["muted"]), linecolor="rgba(0,0,0,0)", automargin=True)
    return fig


def class_colors(p):
    return {0: p["good"], 1: p["bad"]}


# ------------------------------------------------------------------ model performance
def model_comparison(comp: pd.DataFrame, p: dict) -> go.Figure:
    """Grouped bars: metric on x, one bar per model (fixed model->colour mapping)."""
    fig = go.Figure()
    for model in comp.index:
        fig.add_bar(name=model, x=list(comp.columns), y=comp.loc[model].values, marker_color=p["models"][model],
                    marker_cornerradius=4, text=[f"{v:.3f}" for v in comp.loc[model].values], textposition="outside",
                    textfont=dict(color=p["text"], size=11), hovertemplate=f"<b>{model}</b><br>%{{x}}: %{{y:.4f}}<extra></extra>")
    fig.update_layout(**_base(p, 360), barmode="group", bargap=0.28, bargroupgap=0.06)
    fig.update_yaxes(range=[0, 1.1], tickformat=".0%")
    return _axes(fig, p)


def radar(comp: pd.DataFrame, p: dict) -> go.Figure:
    cats = list(comp.columns)
    fig = go.Figure()
    for model in comp.index:
        v = list(comp.loc[model].values)
        fig.add_trace(go.Scatterpolar(r=v + v[:1], theta=cats + cats[:1], name=model, line=dict(color=p["models"][model], width=2),
                                      fill="toself", fillcolor="rgba(128,128,128,0.06)",
                                      hovertemplate=f"<b>{model}</b><br>%{{theta}}: %{{r:.3f}}<extra></extra>"))
    fig.update_layout(**_base(p, 390, margin=dict(l=76, r=76, t=30, b=50), legend=dict(orientation="h", y=-0.08, x=0.5, xanchor="center", font=dict(color=p["muted"]))), polar=dict(bgcolor="rgba(0,0,0,0)",
                      radialaxis=dict(range=[0, 1], gridcolor=p["grid"], tickfont=dict(color=p["faint"], size=10), linecolor=p["grid"]),
                      angularaxis=dict(gridcolor=p["grid"], tickfont=dict(color=p["text"]), linecolor=p["grid"])))
    return fig


def confusion_matrix(cm, p: dict, model: str) -> go.Figure:
    cm = np.asarray(cm)
    labels = ["No DR (0)", "DR (1)"]
    base = p["models"][model]
    z = cm / cm.sum(axis=1, keepdims=True)
    text = [[f"<b>{cm[i, j]}</b><br><span style='font-size:11px'>{z[i, j]:.0%} of row</span>" for j in range(2)] for i in range(2)]
    fig = go.Figure(go.Heatmap(z=z, x=labels, y=labels, text=text, texttemplate="%{text}", showscale=False, xgap=3, ygap=3,
                               colorscale=[[0, p["card2"]], [1, base]], zmin=0, zmax=1,
                               hovertemplate="Actual %{y}<br>Predicted %{x}<br>Count: %{customdata}<extra></extra>", customdata=cm))
    fig.update_layout(**_base(p, 300, margin=dict(l=8, r=8, t=8, b=8)))
    fig.update_xaxes(title="Predicted", side="bottom", tickfont=dict(color=p["text"]), title_font=dict(color=p["muted"]))
    fig.update_yaxes(title="Actual", autorange="reversed", tickfont=dict(color=p["text"]), title_font=dict(color=p["muted"]))
    fig.update_traces(textfont=dict(color="#FFFFFF", size=15))
    return fig


def tuning_chart(tuning: pd.DataFrame, p: dict) -> go.Figure:
    """Train vs validation accuracy for each hyper-parameter setting (one panel per model)."""
    from plotly.subplots import make_subplots
    models = list(dict.fromkeys(tuning["Model"]))
    fig = make_subplots(rows=1, cols=len(models), subplot_titles=models, shared_yaxes=True, horizontal_spacing=0.04)
    for i, m in enumerate(models, 1):
        d = tuning[tuning["Model"] == m]
        col = p["models"].get(m, p["accent"])
        fig.add_scatter(x=d["Setting"], y=d["Train_Acc"], name="Train", mode="lines+markers", line=dict(color=col, width=2, dash="dot"),
                        marker=dict(size=8, color=col, line=dict(color=p["card"], width=2)), showlegend=(i == 1),
                        hovertemplate="%{x}<br>Train: %{y:.3f}<extra></extra>", row=1, col=i)
        fig.add_scatter(x=d["Setting"], y=d["Val_Acc"], name="Validation", mode="lines+markers", line=dict(color=col, width=2.5),
                        marker=dict(size=8, color=col, symbol="diamond", line=dict(color=p["card"], width=2)), showlegend=(i == 1),
                        hovertemplate="%{x}<br>Validation: %{y:.3f}<extra></extra>", row=1, col=i)
    fig.update_layout(**_base(p, 340))
    for a in fig.layout.annotations:
        a.font = dict(color=p["text"], size=12)
    fig.update_yaxes(range=[0.5, 1.02], tickformat=".0%")
    return _axes(fig, p)


# ------------------------------------------------------------------ dataset
def class_distribution(counts: dict, p: dict) -> go.Figure:
    names = ["No DR (0)", "DR (1)"]
    vals = [counts.get(0, 0), counts.get(1, 0)]
    fig = go.Figure(go.Pie(labels=names, values=vals, hole=0.66, sort=False, marker=dict(colors=[p["good"], p["bad"]], line=dict(color=p["card"], width=3)),
                           textinfo="percent", insidetextorientation="horizontal", textfont=dict(color="#fff", size=13), hovertemplate="%{label}<br>%{value} records (%{percent})<extra></extra>"))
    fig.update_layout(**_base(p, 300, showlegend=True, legend=dict(orientation="h", y=-0.05, x=0.5, xanchor="center", font=dict(color=p["muted"]))))
    fig.add_annotation(text=f"<b>{sum(vals):,}</b><br><span style='font-size:11px'>records</span>", showarrow=False,
                       font=dict(size=22, color=p["text"], family="Sora, Inter"))
    return fig


def feature_hist(df: pd.DataFrame, feature: str, target: str, p: dict) -> go.Figure:
    fig = go.Figure()
    for cls, name in [(0, "No DR (0)"), (1, "DR (1)")]:
        fig.add_histogram(x=df.loc[df[target] == cls, feature], name=name, opacity=0.72, marker_color=class_colors(p)[cls], nbinsx=30,
                          hovertemplate=f"{name}<br>%{{x}}: %{{y}} records<extra></extra>")
    fig.update_layout(**_base(p, 320), barmode="overlay", bargap=0.04)
    fig.update_xaxes(title=feature)
    fig.update_yaxes(title="Records")
    return _axes(fig, p)


def feature_box(df: pd.DataFrame, feature: str, target: str, p: dict) -> go.Figure:
    fig = go.Figure()
    for cls, name in [(0, "No DR (0)"), (1, "DR (1)")]:
        fig.add_box(y=df.loc[df[target] == cls, feature], name=name, marker_color=class_colors(p)[cls], boxmean=True, line=dict(width=1.6))
    fig.update_layout(**_base(p, 320), showlegend=False)
    fig.update_yaxes(title=feature)
    return _axes(fig, p)


def corr_heatmap(corr: pd.DataFrame, p: dict) -> go.Figure:
    fig = go.Figure(go.Heatmap(z=corr.values, x=list(corr.columns), y=list(corr.index), zmin=-1, zmax=1, xgap=1, ygap=1,
                               colorscale=[[0, p["bad"]], [0.5, p["card2"]], [1, p["accent"]]],
                               colorbar=dict(thickness=10, tickfont=dict(color=p["muted"]), outlinewidth=0),
                               hovertemplate="%{y} × %{x}<br>r = %{z:.2f}<extra></extra>"))
    fig.update_layout(**_base(p, 520, margin=dict(l=8, r=8, t=8, b=8)))
    fig.update_yaxes(autorange="reversed", tickfont=dict(color=p["muted"], size=10))
    fig.update_xaxes(tickfont=dict(color=p["muted"], size=10), tickangle=-45)
    return fig


def target_corr_bar(s: pd.Series, p: dict) -> go.Figure:
    s = s.sort_values()
    fig = go.Figure(go.Bar(x=s.values, y=s.index, orientation="h", marker_color=[p["accent"] if v >= 0 else p["bad"] for v in s.values],
                           marker_cornerradius=3, hovertemplate="%{y}<br>r = %{x:.3f}<extra></extra>"))
    fig.update_layout(**_base(p, max(320, 22 * len(s) + 60)), showlegend=False)
    fig.update_xaxes(title="Correlation with Class", gridcolor=p["grid"])
    fig.update_yaxes(tickfont=dict(color=p["muted"], size=11), automargin=True)
    return fig


# ------------------------------------------------------------------ prediction
def probability_gauge(p_dr: float, p: dict) -> go.Figure:
    col = p["bad"] if p_dr >= 0.5 else p["good"]
    fig = go.Figure(go.Indicator(mode="gauge+number", value=p_dr * 100, number=dict(suffix="%", font=dict(size=34, color=p["text"], family="Sora, Inter"), valueformat=".1f"),
                                 title=dict(text="Probability of DR", font=dict(size=13, color=p["muted"])),
                                 gauge=dict(axis=dict(range=[0, 100], tickwidth=0, tickcolor=p["muted"], tickfont=dict(color=p["faint"], size=10)),
                                            bar=dict(color=col, thickness=0.32), bgcolor=p["card2"], borderwidth=0,
                                            steps=[dict(range=[0, 50], color="rgba(128,128,128,0.10)"), dict(range=[50, 100], color="rgba(128,128,128,0.18)")],
                                            threshold=dict(line=dict(color=p["text"], width=2), thickness=0.8, value=50))))
    fig.update_layout(**_base(p, 230, margin=dict(l=20, r=20, t=40, b=0)))
    return fig


def contributions_bar(c: pd.Series, p: dict, top: int = 8) -> go.Figure:
    c = c.reindex(c.abs().sort_values(ascending=False).index)[:top].sort_values()
    fig = go.Figure(go.Bar(x=c.values, y=c.index, orientation="h", marker_color=[p["bad"] if v > 0 else p["good"] for v in c.values],
                           marker_cornerradius=3, hovertemplate="%{y}<br>Contribution: %{x:+.3f}<extra></extra>"))
    fig.update_layout(**_base(p, 300), showlegend=False)
    fig.update_xaxes(title="← towards No DR      towards DR →", gridcolor=p["grid"], zeroline=True, zerolinecolor=p["border_strong"])
    fig.update_yaxes(tickfont=dict(color=p["text"], size=11), automargin=True)
    return fig


# ------------------------------------------------------------------ dashboard
def outcome_donut(neg: int, pos: int, p: dict) -> go.Figure:
    fig = go.Figure(go.Pie(labels=["No DR", "DR detected"], values=[neg, pos], hole=0.68, sort=False,
                           marker=dict(colors=[p["good"], p["bad"]], line=dict(color=p["card"], width=3)), textinfo="none",
                           hovertemplate="%{label}: %{value} (%{percent})<extra></extra>"))
    fig.update_layout(**_base(p, 260, legend=dict(orientation="h", y=-0.05, x=0.5, xanchor="center", font=dict(color=p["muted"]))))
    fig.add_annotation(text=f"<b>{neg + pos}</b><br><span style='font-size:11px'>predictions</span>", showarrow=False,
                       font=dict(size=22, color=p["text"], family="Sora, Inter"))
    return fig


def predictions_timeline(h: pd.DataFrame, p: dict) -> go.Figure:
    d = h.assign(day=h["timestamp"].dt.floor("D"), outcome=h["prediction"].map({0: "No DR", 1: "DR detected"}))
    g = d.groupby(["day", "outcome"]).size().unstack(fill_value=0)
    fig = go.Figure()
    for name, col in [("No DR", p["good"]), ("DR detected", p["bad"])]:
        if name in g:
            fig.add_bar(x=g.index, y=g[name], name=name, marker_color=col, marker_cornerradius=3,
                        hovertemplate=f"{name}<br>%{{x|%b %d}}: %{{y}}<extra></extra>")
    fig.update_layout(**_base(p, 260), barmode="stack", bargap=0.35)
    fig.update_xaxes(type="date", tickformat="%b %d")
    return _axes(fig, p)


def probability_hist(h: pd.DataFrame, p: dict) -> go.Figure:
    fig = go.Figure(go.Histogram(x=h["p_dr"] * 100, xbins=dict(start=0, end=100, size=10), marker_color=p["accent"], marker_cornerradius=3,
                                 hovertemplate="%{x}% DR probability: %{y} predictions<extra></extra>"))
    fig.update_layout(**_base(p, 260), bargap=0.12, showlegend=False)
    fig.update_xaxes(title="Predicted probability of DR (%)", range=[0, 100])
    fig.update_yaxes(title="Predictions")
    return _axes(fig, p)
