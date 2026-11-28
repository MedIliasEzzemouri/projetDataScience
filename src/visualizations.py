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


FREQUENCES_FR = {"Daily": "Chaque jour", "Weekly": "Chaque semaine", "Monthly or Infrequent": "Mensuel ou occasionnel"}
TEMPS_FR = {"4+ hours/day": "4 h ou plus par jour", "1-2 hours/day": "1 à 2 h par jour", "2-4 hours/day": "2 à 4 h par jour", "<1 hour every day": "Moins de 1 h chaque jour", "<1 hour and not every day": "Moins de 1 h, pas tous les jours"}
TACHES_FR = {
    "Analyzing data, logs, metrics, or query results": "Analyser données, logs, métriques ou requêtes",
    "Answering complex or ambiguous technical questions": "Répondre aux questions techniques complexes ou ambiguës",
    "Answering straightforward technical questions": "Répondre aux questions techniques simples",
    "Architecture or technical design exploration": "Explorer l'architecture ou la conception technique",
    "Creating or configuring development/test environments": "Créer ou configurer les environnements de développement/test",
    "Debugging, troubleshooting, or refactoring code": "Déboguer, dépanner ou refactoriser le code",
    "Deploying, operating, or troubleshooting production systems": "Déployer, exploiter ou dépanner la production",
    "Finding or fixing security issues": "Identifier ou corriger les problèmes de sécurité",
    "Generating code in a familiar area": "Générer du code dans un domaine connu",
    "Generating code in an unfamiliar area": "Générer du code dans un domaine peu connu",
    "Generating visual, audio, or multimedia elements": "Générer des éléments visuels, audio ou multimédias",
    "Product, UX, or visual design": "Concevoir le produit, l'UX ou le design visuel",
    "Reviewing code, pull requests, or design decisions": "Relire le code, les PR ou les choix de conception",
    "Searching, summarizing, or interpreting internal knowledge": "Rechercher, synthétiser ou interpréter les connaissances internes",
    "Understanding or onboarding to a new codebase": "Comprendre ou découvrir une nouvelle base de code",
    "Writing documentation, comments, or knowledge base content": "Rédiger documentation, commentaires ou base de connaissances",
    "Writing emails, messages, summaries, or other communication": "Rédiger e-mails, messages, synthèses ou autres communications",
    "Writing or improving tests": "Écrire ou améliorer les tests",
    "Writing tickets, requirements, plans, or project updates": "Rédiger tickets, exigences, plans ou suivis de projet",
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

    frequences = frequences.assign(Frequence=frequences["Frequence"].replace(FREQUENCES_FR))
    fig = px.bar(
        frequences,
        x="Outil",
        y="Nombre",
        color="Frequence",
        barmode="stack",
        category_orders={"Frequence": list(FREQUENCES_FR.values())},
        color_discrete_map={"Chaque jour": "#38BDF8", "Chaque semaine": "#818CF8", "Mensuel ou occasionnel": "#64748B"},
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

    perspectives = perspectives.assign(Tache=perspectives["Tache"].replace(TACHES_FR))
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

    resultats = resultats.assign(Temps=resultats["Temps"].replace(TEMPS_FR))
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
