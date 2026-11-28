import pandas as pd

from src.filters import filtrer_zone


EXCLUSIONS = {
    "AITrust": ["Not sure / I do not use AI tools"],
    "AIAvoid": [],
    "KnowledgeSourceAI": [],
    "KnowAgentTrust": ["I do not use AI tools or agents for work"],
    "AIRetain": []
}

ORDRE_SOURCES = [
    "Least important",
    "Not very important",
    "Somewhat important",
    "Important",
    "Very important"
]

NON_EVITEMENT = "I do not avoid using AI at work or school"

LIBELLES = {
    "AITrust": {
        "I trust it when I can easily verify the output":
            "Confiance si je peux vérifier facilement",
        "I trust it for many tasks, but not important work decisions":
            "Confiance sauf pour les décisions importantes",
        "I trust it for low-risk work tasks only":
            "Confiance pour les tâches à faible risque",
        "I do not trust it for most work tasks":
            "Pas de confiance pour la plupart des tâches",
        "I trust it for many tasks, including important work decisions":
            "Confiance y compris pour les décisions importantes"
    },
    "AIAvoid": {
        "I do not avoid using AI at work or school":
            "N'évite pas l'IA",
        "Concern over losing job skills or training an AI to replace you":
            "Perte de compétences ou remplacement",
        "Moral or ethical concerns":
            "Raisons morales ou éthiques",
        "Issues with privacy or security":
            "Confidentialité ou sécurité",
        "Environmental concerns":
            "Raisons environnementales",
        "Other, please specify:":
            "Autre",
        "Difficulty or lack of training":
            "Difficulté ou manque de formation"
    },
    "KnowledgeSourceAI": {
        "Least important": "Pas du tout important",
        "Not very important": "Peu important",
        "Somewhat important": "Assez important",
        "Important": "Important",
        "Very important": "Très important"
    },
    "KnowAgentTrust": {
        "I decide exactly what information to give the AI tool":
            "Je décide exactement des informations fournies",
        "I choose from available sources, files, or systems":
            "Je choisis parmi les sources disponibles",
        "The AI tool chooses the information automatically":
            "L'outil choisit automatiquement",
        "I am not sure what information the AI tool uses":
            "Je ne sais pas quelles informations sont utilisées",
        "Someone else manages what information the AI tool can access":
            "Quelqu'un d'autre gère l'accès"
    },
    "AIRetain": {
        "Just me": "Moi seul",
        "My organization centrally": "Mon organisation",
        "I do not want AI to retain memory": "Aucune mémoire souhaitée",
        "My team": "Mon équipe",
        "Not sure": "Je ne sais pas"
    }
}


def traduire_modalites(serie, colonne):
    """Traduit les modalités d'une colonne en français."""

    return serie.map(LIBELLES.get(colonne, {})).fillna(serie)


def repartition(df, colonne, ordre=None, traduire=True):
    """Calcule la répartition des réponses valides d'une question."""

    exclure = EXCLUSIONS.get(colonne, [])
    serie = df[colonne].dropna()
    serie = serie[~serie.isin(exclure)]
    total = len(serie)

    comptes = serie.value_counts()

    if ordre is not None:
        comptes = comptes.reindex(ordre, fill_value=0)

    table = comptes.rename_axis("Modalite").reset_index(name="Nombre")

    if traduire:
        table["Modalite"] = traduire_modalites(table["Modalite"], colonne)

    table["Part"] = (
        (table["Nombre"] / total * 100).round(1) if total else 0.0
    )

    return table, total


def calculer_evitement(df):
    """Calcule la part des répondants qui évitent l'IA."""

    serie = df["AIAvoid"].dropna()
    total = len(serie)
    evitent = int((serie != NON_EVITEMENT).sum())

    return {
        "repondants": total,
        "evitent": evitent,
        "part": round(evitent / total * 100, 1) if total else float("nan")
    }


def repartition_motifs(df):
    """Répartit les motifs parmi les répondants qui évitent l'IA."""

    evitent = df[df["AIAvoid"] != NON_EVITEMENT]
    serie = evitent["AIAvoid"].dropna()
    total = len(serie)

    table = (
        serie.value_counts()
        .rename_axis("Modalite")
        .reset_index(name="Nombre")
    )

    table["Modalite"] = traduire_modalites(table["Modalite"], "AIAvoid")
    table["Part"] = (
        (table["Nombre"] / total * 100).round(1) if total else 0.0
    )

    return table, total


def comparer_zones_confiance(df, colonne):
    """Compare la répartition d'une question entre les trois zones."""

    resultats = []

    for zone in ["France", "Europe", "Monde"]:

        table, total = repartition(filtrer_zone(df, zone), colonne)

        table["Zone"] = zone
        table["N_valides"] = total
        resultats.append(table)

    return pd.concat(resultats, ignore_index=True)


def ajouter_anciennete(df):
    """Ajoute des tranches d'ancienneté de pratique du code."""

    df = df.copy()

    annees = pd.to_numeric(df["YearsCode"], errors="coerce")

    df["Anciennete"] = pd.cut(
        annees,
        bins=[-1, 4, 9, 19, 100],
        labels=["0 à 4 ans", "5 à 9 ans", "10 à 19 ans", "20 ans et plus"]
    )

    return df


def croiser(df, colonne, segment, effectif_min=30):
    """Croise une question avec un segment, en masquant les petits effectifs."""

    exclure = EXCLUSIONS.get(colonne, [])

    base = df.dropna(subset=[colonne, segment])
    base = base[~base[colonne].isin(exclure)]

    effectifs = base[segment].value_counts()
    retenus = effectifs[effectifs >= effectif_min].index

    base = base[base[segment].isin(retenus)]

    table = pd.crosstab(
        base[segment], base[colonne], normalize="index"
    ) * 100

    table = table.round(1).rename(columns=LIBELLES.get(colonne, {}))

    return table, effectifs[effectifs.index.isin(retenus)], len(base)


def legende_population(total, zone, question, annee=2026):
    """Construit la légende de population affichée sous chaque figure."""

    nombre = f"{total:,}".replace(",", " ")

    return (
        f"Population : répondants à l'enquête Stack Overflow {annee} "
        f"dont le code est une part principale du travail. "
        f"Zone : {zone}. Question : « {question} ». "
        f"n = {nombre}. Répondants volontaires : les résultats ne sont "
        f"pas représentatifs de l'ensemble des développeurs."
    )