import pandas as pd

from src.filters import filtrer_zone


def calculer_taux_adoption(df):
    """Calcule le taux d'adoption parmi les réponses valides."""

    valides = df[
        df["Adoption_IA"].isin([
            "Utilisateur",
            "Non-utilisateur"
        ])
    ]

    if valides.empty:
        return float("nan")

    return round(
        valides["Adoption_IA"].eq("Utilisateur").mean() * 100,
        2
    )


def calculer_taux_quotidien(df):
    """Calcule le taux d'utilisation quotidienne observé."""

    utilisateurs = df[
        (df["Adoption_IA"] == "Utilisateur")
        & df["Frequence_renseignee"]
    ]

    if utilisateurs.empty:
        return float("nan")

    return round(
        utilisateurs["Usage_quotidien_IA"].mean() * 100,
        2
    )


def calculer_kpi(df):
    """Regroupe les principaux indicateurs de l'axe 1."""

    return {
        "population": len(df),

        "utilisateurs": int(
            df["Adoption_IA"].eq("Utilisateur").sum()
        ),

        "non_utilisateurs": int(
            df["Adoption_IA"].eq("Non-utilisateur").sum()
        ),

        "sans_reponse": int(
            df["Adoption_IA"].eq("Sans réponse").sum()
        ),

        "contradictoires": int(
            df["Adoption_IA"].eq(
                "Réponse contradictoire"
            ).sum()
        ),

        "reponses_valides": int(
            df["Adoption_IA"].isin([
                "Utilisateur",
                "Non-utilisateur"
            ]).sum()
        ),

        "frequences_valides": int(
            (
                df["Adoption_IA"].eq("Utilisateur")
                & df["Frequence_renseignee"]
            ).sum()
        ),

        "taux_adoption": calculer_taux_adoption(df),

        "taux_quotidien": calculer_taux_quotidien(df)
    }


def comparer_zones(df):
    """Compare les indicateurs des trois zones."""

    resultats = []

    for zone in ["France", "Europe", "Monde"]:

        population = filtrer_zone(df, zone)

        kpi = calculer_kpi(population)

        resultats.append({
            "Zone": zone,
            "Population": kpi["population"],
            "Reponses_valides": kpi["reponses_valides"],
            "Utilisateurs": kpi["utilisateurs"],
            "Taux_adoption": kpi["taux_adoption"],
            "Taux_quotidien": kpi["taux_quotidien"],
            "Frequences_valides": kpi["frequences_valides"]
        })

    return pd.DataFrame(resultats)


def analyser_frequences(df):
    """Analyse les fréquences par catégorie d'outil."""

    colonnes = {
        "AIFreq_1": "Assistants de code",
        "AIFreq_2": "Chat IA",
        "AIFreq_3": "Agents IA",
        "AIFreq_4": "Outils IA internes"
    }

    resultats = []

    for colonne, outil in colonnes.items():

        frequences = df[colonne].value_counts()

        for frequence, nombre in frequences.items():

            resultats.append({
                "Outil": outil,
                "Frequence": frequence,
                "Nombre": nombre,
                "N_valides": int(df[colonne].notna().sum())
            })

    return pd.DataFrame(
        resultats,
        columns=[
            "Outil", "Frequence", "Nombre", "N_valides"
        ]
    )


def _reponses_perspectives(df):
    """Identifie les tâches dont l'usage IA devrait augmenter."""

    perspectives = (
        df[["ResponseId", "AIWorkExpectMore"]]
        .dropna()
        .assign(
            Tache=lambda x:
            x["AIWorkExpectMore"].str.split(";")
        )
        .explode("Tache")
    )

    perspectives["Tache"] = (
        perspectives["Tache"].str.strip()
    )

    perspectives = perspectives[
        perspectives["Tache"].ne("")
    ]

    return perspectives.drop_duplicates(["ResponseId", "Tache"])


def compter_repondants_perspectives(df):
    return _reponses_perspectives(df)["ResponseId"].nunique()


def analyser_perspectives(df):
    """Identifie les dix tâches les plus citées."""
    return (
        _reponses_perspectives(df)["Tache"]
        .value_counts()
        .head(10)
        .rename_axis("Tache")
        .reset_index(name="Nombre")
    )

def analyser_experience(df):
    """Compare l'adoption selon l'expérience."""

    resultats = []

    for tranche, groupe in df.groupby(
        "Tranche_experience",
        observed=True
    ):

        kpi = calculer_kpi(groupe)

        resultats.append({
            "Experience": str(tranche),
            "Population": kpi["population"],
            "Reponses_valides": kpi["reponses_valides"],
            "Taux_adoption": kpi["taux_adoption"],
            "Taux_quotidien": kpi["taux_quotidien"],
            "Frequences_valides": kpi["frequences_valides"]
        })

    return pd.DataFrame(
        resultats,
        columns=[
            "Experience",
            "Population",
            "Reponses_valides",
            "Taux_adoption",
            "Taux_quotidien",
            "Frequences_valides"
        ]
    )

def analyser_temps_ia(df):
    """Analyse le temps consacré à l'IA au travail."""

    reponses = df["AIDaily"].dropna()

    resultats = (
        reponses.value_counts()
        .rename_axis("Temps")
        .reset_index(name="Nombre")
    )

    resultats["Pourcentage"] = (
        resultats["Nombre"] / len(reponses) * 100
    ).round(2)

    return resultats
