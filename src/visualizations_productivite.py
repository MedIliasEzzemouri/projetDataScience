"""Visualisations Plotly pour l'axe 3 : productivité et bénéfices.

Aucun calcul métier ici : ce module met uniquement en forme
les tableaux préparés par src/analysis_productivite.py.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.analysis_productivite import SEUIL_EFFECTIF_MIN


COULEURS_ZONES = {
    "France": "#38BDF8",
    "Europe": "#818CF8",
    "Monde": "#2DD4BF",
}

COULEURS_IMPACTS = {
    "Très utile": "#38BDF8",
    "Utile": "#2DD4BF",
    "Neutre / sans avis": "#64748B",
    "Peu ou pas utile": "#F59E0B",
}

COULEURS_SATISFACTION = {
    "Fortement améliorée": "#2DD4BF",
    "Plutôt améliorée": "#38BDF8",
    "Aucun changement": "#64748B",
    "Plutôt diminuée": "#FB923C",
    "Fortement diminuée": "#EF4444",
}

COULEURS_JOBEASE_AI = {
    "Raison principale (IA)": "#38BDF8",
    "L'IA a contribué": "#2DD4BF",
    "L'IA n'était pas une raison": "#64748B",
    "Incertain": "#818CF8",
}


def _appliquer_theme(fig: go.Figure, hauteur: int = 440) -> go.Figure:
    """Applique la charte sombre cohérente avec le reste de l'application."""
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=hauteur,
        margin=dict(l=10, r=30, t=115, b=20),
        title=dict(x=0, xanchor="left", y=0.96, yanchor="top", font=dict(size=16)),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title_text=""),
    )
    fig.update_xaxes(gridcolor="#2A3444", zeroline=False)
    fig.update_yaxes(gridcolor="#2A3444", zeroline=False)
    return fig


def graphique_utilite_taches(utilite_df: pd.DataFrame, zone: str) -> go.Figure:
    """Barres empilées à 100 % de l'utilité perçue par tâche."""
    df_trie = utilite_df.dropna(subset=["Taux_positif"]).sort_values(
        "Taux_positif", ascending=True
    )

    fig = go.Figure()
    for modalite, couleur in COULEURS_IMPACTS.items():
        valeurs = df_trie[modalite]
        fig.add_bar(
            y=df_trie["Tache"],
            x=valeurs,
            name=modalite,
            orientation="h",
            marker_color=couleur,
            text=[f"{v:.0f} %" if v >= 7 else "" for v in valeurs],
            textposition="inside",
            customdata=df_trie["N"],
            hovertemplate=(
                "%{y}<br>" + modalite + " : %{x:.1f} %<br>"
                "N = %{customdata}<extra></extra>"
            ),
        )

    fig.update_layout(
        barmode="stack",
        title=f"Utilité perçue de l'IA selon la tâche — {zone}",
        xaxis_title="Part des répondants (%)",
        yaxis_title="",
    )
    fig.update_xaxes(range=[0, 100], ticksuffix=" %")
    return _appliquer_theme(fig, hauteur=430)


def graphique_utilite_zones(comparaison_df: pd.DataFrame) -> go.Figure:
    """Compare le taux d'utilité positive (Très utile + Utile) entre zones."""
    ordre = (
        comparaison_df[comparaison_df["Zone"] == "France"]
        .sort_values("Taux_positif", ascending=True)["Tache"]
        .tolist()
    )

    fig = px.bar(
        comparaison_df,
        x="Taux_positif",
        y="Tache",
        color="Zone",
        barmode="group",
        orientation="h",
        color_discrete_map=COULEURS_ZONES,
        category_orders={"Tache": ordre, "Zone": ["France", "Europe", "Monde"]},
        hover_data={"N": True, "IC95_bas": True, "IC95_haut": True},
        text_auto=".0f",
        title="Part jugeant l'IA utile ou très utile : France, Europe et Monde",
    )

    fig.update_traces(texttemplate="%{x:.0f} %", textposition="outside")
    fig.update_xaxes(title="Utile ou très utile (%)", range=[0, 105], ticksuffix=" %")
    fig.update_yaxes(title="")
    return _appliquer_theme(fig, hauteur=500)


def graphique_satisfaction_taches(sat_df: pd.DataFrame, zone: str) -> go.Figure:
    """Barres empilées à 100 % de l'évolution de la satisfaction par tâche."""
    df_trie = sat_df.dropna(subset=["Taux_ameliore"]).sort_values(
        "Taux_ameliore", ascending=True
    )

    fig = go.Figure()
    for modalite, couleur in COULEURS_SATISFACTION.items():
        valeurs = df_trie[modalite]
        fig.add_bar(
            y=df_trie["Tache"],
            x=valeurs,
            name=modalite,
            orientation="h",
            marker_color=couleur,
            text=[f"{v:.0f} %" if v >= 7 else "" for v in valeurs],
            textposition="inside",
            customdata=df_trie["N"],
            hovertemplate=(
                "%{y}<br>" + modalite + " : %{x:.1f} %<br>"
                "N = %{customdata}<extra></extra>"
            ),
        )

    fig.update_layout(
        barmode="stack",
        title=f"Impact de l'IA sur la satisfaction par tâche — {zone}",
        xaxis_title="Part des répondants (%)",
        yaxis_title="",
    )
    fig.update_xaxes(range=[0, 100], ticksuffix=" %")
    return _appliquer_theme(fig, hauteur=440)


def graphique_matrice_utilite_sat(croise_df: pd.DataFrame, zone: str) -> go.Figure:
    """Croise utilité positive et amélioration de la satisfaction (quadrant ESN)."""
    d = croise_df.dropna(subset=["Taux_utile", "Taux_ameliore"]).copy()
    if d.empty:
        return _appliquer_theme(go.Figure(), hauteur=420)

    fig = px.scatter(
        d,
        x="Taux_utile",
        y="Taux_ameliore",
        size="Taux_diminue",
        color="Taux_diminue",
        text="Tache",
        color_continuous_scale=["#2DD4BF", "#F59E0B", "#EF4444"],
        hover_data={
            "N_utilite": True,
            "N_satisfaction": True,
            "Taux_diminue": ":.1f",
            "Solde_net": ":.1f",
        },
        title=f"Utilité vs satisfaction par tâche — {zone} (taille = part de baisse)",
    )

    fig.update_traces(
        textposition="top center",
        marker=dict(sizemin=12, line=dict(width=1, color="#0E1117")),
    )
    positions = {
        "Débogage / refactoring": "top center",
        "Documentation": "top left",
        "Implémentation": "middle right",
        "Architecture": "bottom left",
        "Revue de code": "bottom right",
        "Design": "top center",
        "Communication": "top center",
    }
   

    moy_u = float(d["Taux_utile"].mean())
    moy_s = float(d["Taux_ameliore"].mean())
    fig.add_vline(x=moy_u, line_dash="dash", line_color="#64748B")
    fig.add_hline(y=moy_s, line_dash="dash", line_color="#64748B")

    fig.update_xaxes(
        title="Utile ou très utile (%)",
        range=[max(0, d["Taux_utile"].min() - 10), 100],
        ticksuffix=" %",
    )
    fig.update_yaxes(
        title="Satisfaction améliorée (%)",
        range=[max(0, d["Taux_ameliore"].min() - 10), 100],
        ticksuffix=" %",
    )
    fig.update_coloraxes(colorbar_title="Baisse (%)")
    return _appliquer_theme(fig, hauteur=470)


def graphique_segments_heatmap(
    table: pd.DataFrame,
    sizes: pd.Series,
    titre: str,
    min_n: int = SEUIL_EFFECTIF_MIN,
) -> go.Figure:
    """Carte de chaleur : taux d'utilité positive par segment et par tâche."""
    if table.empty:
        return _appliquer_theme(go.Figure(), hauteur=320)

    valeurs = table.to_numpy(dtype=float)
    texte = np.where(
        np.isnan(valeurs),
        f"n < {min_n}",
        np.vectorize(lambda v: f"{v:.0f} %")(np.nan_to_num(valeurs)),
    )
    labels_y = [f"{seg} (n={int(sizes[seg])})" for seg in table.index]

    fig = go.Figure(
        go.Heatmap(
            z=valeurs,
            x=list(table.columns),
            y=labels_y,
            text=texte,
            texttemplate="%{text}",
            colorscale=[[0, "#1C2330"], [0.5, "#818CF8"], [1, "#38BDF8"]],
            zmin=20,
            zmax=95,
            colorbar=dict(title="Utile (%)", ticksuffix=" %"),
            hovertemplate="%{y}<br>%{x} : %{z:.1f} %<extra></extra>",
        )
    )

    fig.update_layout(title=titre)
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(tickangle=-20)
    return _appliquer_theme(fig, hauteur=max(330, 52 * len(table) + 150))


def graphique_jobease(jobease_df: pd.DataFrame, zone: str) -> go.Figure:
    """Classement des facteurs ayant facilité le travail sur 6 mois."""
    df_trie = jobease_df.sort_values("Part", ascending=True)

    fig = px.bar(
        df_trie,
        x="Part",
        y="Facteur",
        orientation="h",
        text="Part",
        hover_data=["Nombre"],
        color_discrete_sequence=["#38BDF8"],
        title=f"Facteur ayant le plus facilité le travail (6 derniers mois) — {zone}",
    )

    fig.update_traces(texttemplate="%{x:.1f} %", textposition="outside")
    fig.update_xaxes(title="Part des répondants (%)", range=[0, max(35, df_trie["Part"].max() + 8)], ticksuffix=" %")
    fig.update_yaxes(title="")
    return _appliquer_theme(fig, hauteur=460)


def graphique_jobease_ai(jobease_ai_df: pd.DataFrame, zone: str) -> go.Figure:
    """Part d'attribution à l'IA parmi les facteurs facilitants (JobEaseAI)."""
    fig = px.pie(
        jobease_ai_df,
        names="Reponse",
        values="Nombre",
        hole=0.55,
        color="Reponse",
        color_discrete_map=COULEURS_JOBEASE_AI,
        title=f"L'IA a-t-elle contribué à ces gains ? — {zone}",
    )
    fig.update_traces(textinfo="percent+label")
    return _appliquer_theme(fig, hauteur=420)