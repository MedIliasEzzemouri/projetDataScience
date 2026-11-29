"""Charte graphique, figures Plotly et composants d'interface. Aucun calcul ici."""

from __future__ import annotations

import html

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

COLORS = {
    "background": "#0e1117",
    "sidebar": "#1c2330",
    "card": "#1b2432",
    "primary": "#38bdf8",    # bleu : axe 2, couleur principale
    "secondary": "#a78bfa",  # violet : axe 5
    "muted": "#64748b",
    "text": "#e5e7eb",
    "grid": "#2a3444",
}
ZONE_COLORS = {"France": COLORS["primary"], "Europe": COLORS["secondary"], "Monde": COLORS["muted"]}

CSS = f"""
<style>
.block-container {{ padding-top: 2rem; max-width: 1300px; }}
.section-header {{ font-size: 1.6rem; font-weight: 600; margin: 0 0 .2rem 0; }}
.kpi-card {{
    background: {COLORS["card"]}; border: 1px solid {COLORS["grid"]}; border-radius: 12px;
    padding: 1rem 1.1rem; min-height: 150px;
}}
.kpi-label {{ color: #9ca3af; font-size: .85rem; margin-bottom: .35rem; }}
.kpi-value {{ font-size: 1.6rem; font-weight: 600; line-height: 1.2; }}
.kpi-help {{ color: #9ca3af; font-size: .78rem; margin-top: .35rem; }}
div[data-testid="stTabs"] button p {{ font-size: .95rem; }}
</style>
"""


def inject_css() -> None:
    """Applique le style commun (cartes KPI, marges). À appeler une fois par exécution."""
    st.markdown(CSS, unsafe_allow_html=True)


def section_header(number: str, title: str, color: str = COLORS["primary"]) -> None:
    """Titre de section numéroté, ex. « 02 — Outils et usages »."""
    st.markdown(
        f'<p class="section-header" style="color:{color}">{number} — {html.escape(title)}</p>',
        unsafe_allow_html=True,
    )


def kpi_card(label: str, value: str, help_text: str = "", color: str = COLORS["primary"]) -> None:
    """Carte d'indicateur : libellé, valeur, et une ligne de contexte (dénominateur)."""
    st.markdown(
        f"""<div class="kpi-card">
              <div class="kpi-label">{html.escape(label)}</div>
              <div class="kpi-value" style="color:{color}">{html.escape(value)}</div>
              <div class="kpi-help">{html.escape(help_text)}</div>
            </div>""",
        unsafe_allow_html=True,
    )


def style_figure(fig: go.Figure, height: int = 450, percent_axis: str | None = "x") -> go.Figure:
    """Applique la charte sombre à une figure."""
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=COLORS["text"], size=13),
        height=height,
        # Marge haute : la légende ne chevauche pas le titre.
        margin=dict(l=10, r=40, t=90, b=10),
        title=dict(y=0.98, yanchor="top", x=0, xanchor="left", font=dict(size=16)),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title_text=""),
    )
    fig.update_xaxes(gridcolor=COLORS["grid"], zeroline=False)
    fig.update_yaxes(gridcolor=COLORS["grid"], zeroline=False)
    if percent_axis == "x":
        fig.update_xaxes(tickformat=".0%")
    elif percent_axis == "y":
        fig.update_yaxes(tickformat=".0%")
    return fig


def bar_chart(
    table: pd.DataFrame,
    title: str = "",
    colors: dict[str, str] | None = None,
    height: int | None = None,
) -> go.Figure:
    """Barres horizontales groupées : une ligne par modalité, une colonne par série (ex. zone)."""
    colors = colors or ZONE_COLORS
    fig = go.Figure()
    for i, series in enumerate(table.columns):
        values = table[series]
        fig.add_bar(
            y=table.index, x=values, name=str(series), orientation="h",
            marker_color=colors.get(series, list(ZONE_COLORS.values())[i % 3]),
            text=[f"{v:.0%}" for v in values], textposition="outside", cliponaxis=False,
            hovertemplate="%{y}<br>" + str(series) + " : %{x:.1%}<extra></extra>",
        )
    fig.update_layout(barmode="group", title=title, bargap=0.25)
    fig.update_yaxes(autorange="reversed")
    rows = len(table) * max(1, len(table.columns))
    return style_figure(fig, height=height or max(300, 26 * rows + 120))


def heatmap(
    table: pd.DataFrame,
    sizes: pd.Series,
    title: str = "",
    min_n: int = 30,
    color: str = COLORS["primary"],
) -> go.Figure:
    """Carte de chaleur des parts ; les groupes masqués (NaN) affichent « n < min_n »."""
    values = table.to_numpy(dtype=float)
    text = np.where(np.isnan(values), f"n < {min_n}", np.vectorize(lambda v: f"{v:.0%}")(np.nan_to_num(values)))
    fig = go.Figure(go.Heatmap(
        z=values, x=list(table.columns),
        y=[f"{g} (n={sizes[g]})" for g in table.index],
        text=text, texttemplate="%{text}", colorscale=[[0, COLORS["card"]], [1, color]],
        zmin=0, zmax=np.nanmax(values) if np.isfinite(values).any() else 1,
        colorbar=dict(tickformat=".0%"), hovertemplate="%{y}<br>%{x} : %{z:.1%}<extra></extra>",
    ))
    fig.update_layout(title=title)
    fig.update_yaxes(autorange="reversed")
    return style_figure(fig, height=max(320, 48 * len(table) + 140), percent_axis=None)


CATEGORY_COLORS = ["#a78bfa", "#38bdf8", "#34d399", "#fbbf24", "#f472b6", "#fb923c", "#94a3b8"]


def rate_bars(
    table: pd.DataFrame,
    reference: float,
    title: str = "",
    color: str = COLORS["secondary"],
    min_n: int = 30,
) -> go.Figure:
    """Taux par groupe avec IC95 et ligne de référence (moyenne de la zone)."""
    shown = table[~table["masque"]]
    fig = go.Figure(go.Bar(
        y=[f"{g} (n={n})" for g, n in zip(shown.index, shown["n"])], x=shown["taux"], orientation="h",
        marker_color=color, text=[f"{v:.0%}" for v in shown["taux"]],
        textposition="inside", insidetextanchor="start", textfont=dict(color=COLORS["background"]),
        error_x=dict(type="data", symmetric=False, color=COLORS["text"], thickness=1.2,
                     array=shown["ic95_haut"] - shown["taux"], arrayminus=shown["taux"] - shown["ic95_bas"]),
        hovertemplate="%{y}<br>%{x:.1%}<extra></extra>",
    ))
    fig.add_vline(x=reference, line_dash="dash", line_color=COLORS["muted"],
                  annotation_text=f"moyenne {reference:.0%}", annotation_position="top")
    hidden = table[table["masque"]]
    if len(hidden):
        fig.add_annotation(text=f"Masqués (n < {min_n}) : " + ", ".join(map(str, hidden.index)),
                           showarrow=False, xref="paper", yref="paper", x=0, y=-0.12, font_size=11)
    fig.update_layout(title=title, showlegend=False)
    fig.update_xaxes(range=[0, 1])
    fig.update_yaxes(autorange="reversed")
    return style_figure(fig, height=max(300, 46 * len(shown) + 160))


def stacked_bar(table: pd.DataFrame, sizes: pd.Series, title: str = "", min_n: int = 30) -> go.Figure:
    """Barres empilées à 100 % : une barre par groupe, une couleur par réponse."""
    labels = [f"{g} (n={sizes[g]})" if sizes[g] >= min_n else f"{g} (n < {min_n})" for g in table.index]
    fig = go.Figure()
    for i, answer in enumerate(table.columns):
        values = table[answer]
        fig.add_bar(
            y=labels, x=values, name=str(answer), orientation="h",
            marker_color=CATEGORY_COLORS[i % len(CATEGORY_COLORS)],
            text=[f"{v:.0%}" if v >= 0.06 else "" for v in values.fillna(0)], textposition="inside",
            hovertemplate="%{y}<br>" + str(answer) + " : %{x:.1%}<extra></extra>",
        )
    fig.update_layout(barmode="stack", title=title)
    fig.update_xaxes(range=[0, 1])
    fig.update_yaxes(autorange="reversed")
    return style_figure(fig, height=max(320, 44 * len(table) + 170))


def gap_heatmap(
    gaps: pd.DataFrame,
    sizes: pd.Series,
    negative: set[str],
    title: str = "",
    min_n: int = 30,
) -> go.Figure:
    """Écarts à la moyenne en points. Violet = favorable, orange = défavorable."""
    values = gaps.to_numpy(dtype=float)
    # Pour les indicateurs négatifs, un écart positif est défavorable : on inverse la couleur.
    sign = np.array([-1.0 if c in negative else 1.0 for c in gaps.columns])
    colour_values = values * sign
    text = np.where(np.isnan(values), f"n < {min_n}",
                    np.vectorize(lambda v: f"{v:+.0f} pts")(np.nan_to_num(values)))
    limit = max(5.0, np.nanmax(np.abs(colour_values)) if np.isfinite(colour_values).any() else 5.0)
    fig = go.Figure(go.Heatmap(
        z=colour_values, x=list(gaps.columns), y=[f"{g} (n={sizes[g]})" for g in gaps.index],
        text=text, texttemplate="%{text}", zmid=0, zmin=-limit, zmax=limit, showscale=False,
        colorscale=[[0, "#fb923c"], [0.5, COLORS["card"]], [1, COLORS["secondary"]]],
        hovertemplate="%{y}<br>%{x} : %{text}<extra></extra>",
    ))
    fig.update_layout(title=title)
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(tickangle=-25)
    return style_figure(fig, height=max(340, 48 * len(gaps) + 220), percent_axis=None)
