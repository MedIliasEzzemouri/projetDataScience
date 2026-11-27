import pandas as pd


def selectionner_professionnels(df):
    """Sélectionne notre population professionnelle."""

    return df[
        df["CodeMain"] == "I create code as a primary part of my job"
    ].copy()


def classer_adoption(reponse):
    """Classe les répondants selon leur adoption de l'IA."""

    if pd.isna(reponse):
        return "Sans réponse"

    outils = {
        outil.strip().replace("’", "'")
        for outil in reponse.split(";")
        if outil.strip()
    }

    non_utilisateur = "I don't use AI tools"

    if not outils:
        return "Sans réponse"

    if non_utilisateur in outils:

        if len(outils) > 1:
            return "Réponse contradictoire"

        return "Non-utilisateur"

    return "Utilisateur"


def preparer_donnees(df):
    """Prépare les données pour notre application."""

    df = selectionner_professionnels(df)

    df["Adoption_IA"] = df["AISelect"].apply(
        classer_adoption
    )

    colonnes_frequence = [
        "AIFreq_1",
        "AIFreq_2",
        "AIFreq_3",
        "AIFreq_4"
    ]

    df["Usage_quotidien_IA"] = (
        df[colonnes_frequence]
        .eq("Daily")
        .any(axis=1)
    )

    df["Frequence_renseignee"] = (
        df[colonnes_frequence]
        .notna()
        .any(axis=1)
    )

    return df