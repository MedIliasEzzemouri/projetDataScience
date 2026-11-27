import plotly.express as px


COULEURS = {
    "France": "#38BDF8",
    "Europe": "#818CF8",
    "Monde": "#2DD4BF",
    "Utilisateur": "#38BDF8",
    "Non-utilisateur": "#818CF8",
    "Sans réponse": "#64748B",
    "Réponse contradictoire": "#F59E0B"
}


def graphique_adoption(comparaison):
    """Compare l'adoption entre les zones géographiques."""

    fig = px.bar(
        comparaison,
        x="Zone",
        y="Taux_adoption",
        color="Zone",
        color_discrete_map=COULEURS,
        text_auto=".2f",
        hover_data=["Population", "Reponses_valides"],
        title="Adoption de l'IA par zone géographique",
        template="plotly_dark"
    )

    fig.update_traces(
        texttemplate="%{y:.2f} %",
        textposition="outside"
    )

    fig.update_yaxes(
        title="Taux d'adoption (%)",
        range=[0, 110]
    )

    fig.update_layout(
        showlegend=False,
        xaxis_title="Zone géographique"
    )

    return fig


def graphique_repartition(df):
    """Affiche la répartition des répondants."""

    repartition = (
        df["Adoption_IA"]
        .value_counts()
        .rename_axis("Statut")
        .reset_index(name="Nombre")
    )

    fig = px.pie(
        repartition,
        names="Statut",
        values="Nombre",
        hole=0.55,
        color="Statut",
        color_discrete_map=COULEURS,
        title="Répartition des répondants",
        template="plotly_dark"
    )

    fig.update_traces(
        textinfo="percent+label"
    )

    return fig


def graphique_quotidien(comparaison):
    """Compare l'utilisation quotidienne de l'IA."""

    fig = px.bar(
        comparaison,
        x="Zone",
        y="Taux_quotidien",
        color="Zone",
        color_discrete_map=COULEURS,
        text_auto=".2f",
        hover_data=["Frequences_valides"],
        title="Utilisation quotidienne de l'IA",
        template="plotly_dark"
    )

    fig.update_traces(
        texttemplate="%{y:.2f} %",
        textposition="outside"
    )

    fig.update_yaxes(
        title="Utilisation quotidienne (%)",
        range=[0, 110]
    )

    fig.update_layout(showlegend=False)

    return fig


def graphique_frequences(frequences):
    """Affiche les fréquences par catégorie d'outil."""

    fig = px.bar(
        frequences,
        x="Outil",
        y="Nombre",
        color="Frequence",
        barmode="stack",
        hover_data=["N_valides"],
        title="Fréquence d'utilisation des outils IA",
        template="plotly_dark",
        color_discrete_sequence=[
            "#38BDF8",
            "#818CF8",
            "#64748B",
            "#2DD4BF"
        ]
    )

    fig.update_layout(
        xaxis_title="Catégorie d'outil",
        yaxis_title="Nombre de répondants",
        legend_title="Fréquence"
    )

    return fig


def graphique_perspectives(perspectives):
    """Affiche les tâches dont l'usage IA devrait augmenter."""

    fig = px.bar(
        perspectives.sort_values("Nombre"),
        x="Nombre",
        y="Tache",
        orientation="h",
        text="Nombre",
        title="Perspectives d'utilisation de l'IA",
        template="plotly_dark",
        color_discrete_sequence=["#38BDF8"]
    )

    fig.update_layout(
        height=600,
        xaxis_title="Nombre de citations",
        yaxis_title="Tâches"
    )

    return fig
def graphique_experience(resultats):
    """Visualise l'adoption selon l'expérience."""

    fig = px.bar(
        resultats,
        x="Experience",
        y="Taux_adoption",
        text_auto=".2f",
        hover_data=[
            "Population",
            "Reponses_valides"
        ],
        title="Adoption de l'IA selon l'expérience professionnelle",
        template="plotly_dark",
        color_discrete_sequence=["#38BDF8"]
    )

    fig.update_traces(
        texttemplate="%{y:.2f} %",
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Expérience professionnelle",
        yaxis_title="Taux d'adoption (%)",
        yaxis_range=[0, 110]
    )

    return fig


def graphique_temps_ia(resultats):
    """Visualise le temps consacré à l'IA."""

    fig = px.bar(
        resultats.sort_values("Pourcentage"),
        x="Pourcentage",
        y="Temps",
        orientation="h",
        text_auto=".1f",
        hover_data=["Nombre"],
        title="Temps consacré à l'IA au travail",
        template="plotly_dark",
        color_discrete_sequence=["#38BDF8"]
    )

    fig.update_traces(
        texttemplate="%{x:.1f} %",
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Pourcentage de répondants",
        yaxis_title="Temps déclaré",
        xaxis_range=[0, 110],
        height=450,
        showlegend=False
    )

    return fig