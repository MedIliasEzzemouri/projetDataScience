"""Analyse de l'axe 3 : productivité et bénéfices de l'IA.

Ce module ne contient aucune dépendance à Streamlit.
Les calculs portent sur les répondants développeurs professionnels
ayant fourni une réponse valide à chaque question analysée.
"""

from __future__ import annotations

import math
import numpy as np
import pandas as pd

from src.filters import filtrer_zone


SEUIL_EFFECTIF_MIN = 30

TACHES = {
    "1": "Design",
    "2": "Implémentation",
    "3": "Revue de code",
    "4": "Débogage / refactoring",
    "5": "Documentation",
    "6": "Architecture",
    "7": "Communication",
}

ORDRE_IMPACTS = [
    "Very useful",
    "Useful",
    "No strong opinion",
    "More impractical than useful, not useful",
]

LABELS_IMPACTS = {
    "Very useful": "Très utile",
    "Useful": "Utile",
    "No strong opinion": "Neutre / sans avis",
    "More impractical than useful, not useful": "Peu ou pas utile",
}

ORDRE_SATISFACTION = [
    "Greatly improved",
    "Somewhat improved",
    "No change",
    "Somewhat decreased",
    "Greatly decreased",
]

LABELS_SATISFACTION = {
    "Greatly improved": "Fortement améliorée",
    "Somewhat improved": "Plutôt améliorée",
    "No change": "Aucun changement",
    "Somewhat decreased": "Plutôt diminuée",
    "Greatly decreased": "Fortement diminuée",
}

LABELS_JOBEASE = {
    "Access to the right tools or platforms": "Accès aux bons outils / plateformes",
    "Nothing has made my job easier in the past 6 months": "Rien n'a facilité le travail (6 mois)",
    "Supportive teammates, managers, or mentors": "Soutien de l'équipe / managers",
    "Clear priorities or requirements": "Priorités ou besoins clairs",
    "Better processes, workflows, or coordination": "Meilleurs processus / coordination",
    "Enough time, staffing, or resources": "Temps, effectifs ou ressources suffisants",
    "Other, please specify": "Autre facteur",
    "I'm not sure": "Ne sait pas",
    "Helpful documentation or knowledge sharing": "Documentation / partage de connaissances",
    "Reliable systems, infrastructure, or environments": "Systèmes / infrastructures fiables",
    "Leadership activity or organizational changes": "Décisions de direction / organisation",
}

ORDRE_JOBEASE_AI = [
    "Yes, AI or AI agents were the main reason",
    "Yes, AI or AI agents contributed, but were not the main reason",
    "No, AI or AI agents were not a reason",
    "I'm not sure",
]

LABELS_JOBEASE_AI = {
    "Yes, AI or AI agents were the main reason": "Raison principale (IA)",
    "Yes, AI or AI agents contributed, but were not the main reason": "L'IA a contribué",
    "No, AI or AI agents were not a reason": "L'IA n'était pas une raison",
    "I'm not sure": "Incertain",
}

ORDRE_EXPERIENCE = ["0-2 ans", "3-5 ans", "6-10 ans", "11-20 ans", "20+ ans"]

MAPPING_ORG_SIZE = {
    "Just me - I am a freelancer, sole proprietor, etc.": "Freelance",
    "Less than 20 employees": "< 20 sal.",
    "20 to 99 employees": "20-99 sal.",
    "100 to 499 employees": "100-499 sal.",
    "500 to 999 employees": "500-4 999 sal.",
    "1,000 to 4,999 employees": "500-4 999 sal.",
    "5,000 to 9,999 employees": "5 000+ sal.",
    "10,000 or more employees": "5 000+ sal.",
}

ORDRE_TAILLE = [
    "Freelance",
    "< 20 sal.",
    "20-99 sal.",
    "100-499 sal.",
    "500-4 999 sal.",
    "5 000+ sal.",
]

LABELS_ICORPM = {
    "Individual contributor": "Contributeur individuel",
    "Individual contributor in a senior or staff-level role": "Senior / Staff",
    "Both people manager and individual contributor": "Manager & contributeur",
    "People manager": "Manager",
}

ORDRE_PROFIL = [
    "Contributeur individuel",
    "Senior / Staff",
    "Manager & contributeur",
    "Manager",
]

ORDRE_USAGE = ["Usage quotidien", "Usage non quotidien"]


def _normaliser_texte(serie: pd.Series) -> pd.Series:
    """Uniformise les apostrophes typographiques."""
    return serie.astype("string").str.replace("’", "'", regex=False)


def intervalle_wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Calcule l'intervalle de confiance à 95 % de Wilson (en %)."""
    if n <= 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    marge = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (round((centre - marge) * 100, 1), round((centre + marge) * 100, 1))


def ajouter_dimensions_productivite(df: pd.DataFrame) -> pd.DataFrame:
    """Enrichit les données préparées avec les dimensions d'exploration de l'axe 3."""
    data = df.copy()

    exp_num = pd.to_numeric(data["WorkExp"], errors="coerce")
    exp_num = exp_num.where((exp_num >= 0) & (exp_num <= 60))
    data["Tranche_experience"] = pd.cut(
        exp_num,
        bins=[-0.1, 2, 5, 10, 20, 60],
        labels=ORDRE_EXPERIENCE,
        ordered=True,
    )

    data["Taille_entreprise"] = data["OrgSize"].map(MAPPING_ORG_SIZE)
    data["Profil_poste"] = data["ICorPM"].map(LABELS_ICORPM)

    est_utilisateur = data["Adoption_IA"].eq("Utilisateur") & data["Frequence_renseignee"]
    data["Frequence_usage"] = (
        data["Usage_quotidien_IA"]
        .map({True: "Usage quotidien", False: "Usage non quotidien"})
        .where(est_utilisateur)
    )

    return data


def filtrer_population_productivite(
    df: pd.DataFrame,
    experiences: list[str] | None = None,
    tailles: list[str] | None = None,
    profils: list[str] | None = None,
    usages: list[str] | None = None,
) -> pd.DataFrame:
    """Applique les filtres exploratoires choisis par l'utilisateur."""
    res = df
    if experiences:
        res = res[res["Tranche_experience"].isin(experiences)]
    if tailles:
        res = res[res["Taille_entreprise"].isin(tailles)]
    if profils:
        res = res[res["Profil_poste"].isin(profils)]
    if usages:
        res = res[res["Frequence_usage"].isin(usages)]
    return res


def analyser_utilite_taches(df: pd.DataFrame) -> pd.DataFrame:
    """Calcule la distribution de l'utilité perçue (AIImpact_1..7), hors 'Not applicable'."""
    lignes = []
    for idx, tache in TACHES.items():
        col = f"AIImpact_{idx}"
        valides = df[col].dropna()
        valides = valides[valides != "Not applicable"]
        n = len(valides)

        if n == 0:
            lignes.append({
                "Tache": tache,
                "N": 0,
                "Très utile": np.nan,
                "Utile": np.nan,
                "Neutre / sans avis": np.nan,
                "Peu ou pas utile": np.nan,
                "Taux_positif": np.nan,
                "IC95_bas": np.nan,
                "IC95_haut": np.nan,
            })
            continue

        parts = valides.value_counts(normalize=True) * 100
        k_pos = int(valides.isin(["Very useful", "Useful"]).sum())
        ic_bas, ic_haut = intervalle_wilson(k_pos, n)

        ligne = {"Tache": tache, "N": n}
        for mod_en, mod_fr in LABELS_IMPACTS.items():
            ligne[mod_fr] = round(float(parts.get(mod_en, 0.0)), 1)
        ligne["Taux_positif"] = round(k_pos / n * 100, 1)
        ligne["IC95_bas"] = ic_bas
        ligne["IC95_haut"] = ic_haut
        lignes.append(ligne)

    return pd.DataFrame(lignes)


def comparer_utilite_zones(df: pd.DataFrame) -> pd.DataFrame:
    """Compare le taux d'utilité positive par tâche entre France, Europe et Monde."""
    lignes = []
    for zone in ["France", "Europe", "Monde"]:
        pop_zone = filtrer_zone(df, zone)
        util = analyser_utilite_taches(pop_zone)
        util["Zone"] = zone
        lignes.append(util[["Zone", "Tache", "N", "Taux_positif", "IC95_bas", "IC95_haut"]])
    return pd.concat(lignes, ignore_index=True)


def analyser_satisfaction_taches(df: pd.DataFrame) -> pd.DataFrame:
    """Calcule la distribution d'impact sur la satisfaction (AISat_1..7)."""
    lignes = []
    for idx, tache in TACHES.items():
        col = f"AISat_{idx}"
        valides = df[col].dropna()
        n = len(valides)

        if n == 0:
            lignes.append({
                "Tache": tache,
                "N": 0,
                "Fortement améliorée": np.nan,
                "Plutôt améliorée": np.nan,
                "Aucun changement": np.nan,
                "Plutôt diminuée": np.nan,
                "Fortement diminuée": np.nan,
                "Taux_ameliore": np.nan,
                "Taux_diminue": np.nan,
                "Solde_net": np.nan,
            })
            continue

        parts = valides.value_counts(normalize=True) * 100
        ameliore = float(valides.isin(["Greatly improved", "Somewhat improved"]).mean() * 100)
        diminue = float(valides.isin(["Somewhat decreased", "Greatly decreased"]).mean() * 100)

        ligne = {"Tache": tache, "N": n}
        for mod_en, mod_fr in LABELS_SATISFACTION.items():
            ligne[mod_fr] = round(float(parts.get(mod_en, 0.0)), 1)
        ligne["Taux_ameliore"] = round(ameliore, 1)
        ligne["Taux_diminue"] = round(diminue, 1)
        ligne["Solde_net"] = round(ameliore - diminue, 1)
        lignes.append(ligne)

    return pd.DataFrame(lignes)


def croiser_utilite_satisfaction(df: pd.DataFrame) -> pd.DataFrame:
    """Croise utilité positive et amélioration de satisfaction pour chaque tâche."""
    util = analyser_utilite_taches(df)[["Tache", "N", "Taux_positif"]].rename(
        columns={"N": "N_utilite", "Taux_positif": "Taux_utile"}
    )
    sat = analyser_satisfaction_taches(df)[
        ["Tache", "N", "Taux_ameliore", "Taux_diminue", "Solde_net"]
    ].rename(columns={"N": "N_satisfaction"})

    return util.merge(sat, on="Tache")


def analyser_utilite_par_segment(
    df: pd.DataFrame,
    colonne_segment: str,
    ordre: list[str] | None = None,
    min_n: int = SEUIL_EFFECTIF_MIN,
) -> tuple[pd.DataFrame, pd.Series]:
    """Calcule le taux d'utilité positive par tâche et par segment (masque si N < min_n)."""
    sous = df[df[colonne_segment].notna()].copy()
    if sous.empty:
        return pd.DataFrame(), pd.Series(dtype=int)

    if ordre is None:
        categories = list(sous[colonne_segment].dropna().unique())
    else:
        presentes = set(sous[colonne_segment].dropna().unique())
        categories = [c for c in ordre if c in presentes]

    matrice = {}
    effectifs = {}

    for cat in categories:
        groupe = sous[sous[colonne_segment] == cat]
        util = analyser_utilite_taches(groupe).set_index("Tache")
        n_max = int(util["N"].max()) if not util.empty else 0
        effectifs[cat] = n_max

        valeurs = util["Taux_positif"].copy()
        valeurs[util["N"] < min_n] = np.nan
        matrice[cat] = valeurs

    table = pd.DataFrame(matrice).T
    sizes = pd.Series(effectifs, name="N")
    return table, sizes


def analyser_jobease(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Classe les facteurs ayant le plus facilité le travail sur les 6 derniers mois."""
    serie = _normaliser_texte(df["JobEase"].dropna())
    n = len(serie)
    if n == 0:
        return pd.DataFrame(columns=["Facteur", "Nombre", "Part"]), 0

    comptes = serie.value_counts()
    table = pd.DataFrame({
        "Facteur": [LABELS_JOBEASE.get(k, k) for k in comptes.index],
        "Nombre": comptes.values.astype(int),
        "Part": (comptes.values / n * 100).round(1),
    })
    return table, n


def analyser_contribution_ia_jobease(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Mesure la part d'attribution à l'IA parmi les facteurs facilitants (JobEaseAI_1..8)."""
    cols = [f"JobEaseAI_{i}" for i in range(1, 9)]
    serie = _normaliser_texte(df[cols].stack().dropna())
    n = len(serie)
    if n == 0:
        return pd.DataFrame(columns=["Reponse", "Nombre", "Part"]), 0

    comptes = serie.value_counts().reindex(ORDRE_JOBEASE_AI, fill_value=0)
    table = pd.DataFrame({
        "Reponse": [LABELS_JOBEASE_AI.get(k, k) for k in comptes.index],
        "Nombre": comptes.values.astype(int),
        "Part": (comptes.values / n * 100).round(1),
    })
    return table, n


def calculer_kpi_productivite(df: pd.DataFrame) -> dict:
    """Calcule les indicateurs clés de l'axe 3 pour une population donnée."""
    util = analyser_utilite_taches(df).dropna(subset=["Taux_positif"])
    sat = analyser_satisfaction_taches(df).dropna(subset=["Taux_ameliore"])

    if util.empty:
        taux_moyen = float("nan")
        top_util_tache, top_util_taux, top_util_n = "N/D", float("nan"), 0
        n_util_max = 0
    else:
        taux_moyen = round(float(util["Taux_positif"].mean()), 1)
        idx_top = util["Taux_positif"].idxmax()
        top_util_tache = str(util.loc[idx_top, "Tache"])
        top_util_taux = float(util.loc[idx_top, "Taux_positif"])
        top_util_n = int(util.loc[idx_top, "N"])
        n_util_max = int(util["N"].max())

    if sat.empty:
        top_sat_tache, top_sat_taux, top_sat_n = "N/D", float("nan"), 0
    else:
        idx_sat = sat["Taux_ameliore"].idxmax()
        top_sat_tache = str(sat.loc[idx_sat, "Tache"])
        top_sat_taux = float(sat.loc[idx_sat, "Taux_ameliore"])
        top_sat_n = int(sat.loc[idx_sat, "N"])

    return {
        "population": len(df),
        "n_utilite": n_util_max,
        "taux_utile_moyen": taux_moyen,
        "top_util_tache": top_util_tache,
        "top_util_taux": top_util_taux,
        "top_util_n": top_util_n,
        "top_sat_tache": top_sat_tache,
        "top_sat_taux": top_sat_taux,
        "top_sat_n": top_sat_n,
    }


def legende_population(n: int, zone: str, precision: str = "") -> str:
    """Formate la mention de population sous chaque graphique."""
    qui = "Développeurs professionnels"
    if precision:
        qui += f" ({precision})"
    return f"2026 — {zone} — {qui} — N = {n} répondants"