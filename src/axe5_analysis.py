"""Axe 5 : profils, compétences et formation. Sans Streamlit.

Chaque indicateur est un booléen ; <NA> = hors dénominateur.
Une adoption plus faible ne prouve pas un manque de formation.
"""

from __future__ import annotations

import pandas as pd

from src.preparation_axes import MIN_GROUP_SIZE, add_role_family
from src.stats import distribution_by_group, rate_by_group, shares_by_group  # noqa: F401

SENIORITY = {
    "0–2": "Junior (0–5 ans)",
    "3–5": "Junior (0–5 ans)",  # Fusion : trop peu de 0–2 ans en France.
    "6–10": "Intermédiaire (6–10 ans)",
    "11–20": "Confirmé (11–20 ans)",
    "20+": "Senior (20 ans et +)",
}
SENIORITY_ORDER = list(dict.fromkeys(SENIORITY.values()))
JUNIOR, SENIOR = SENIORITY_ORDER[0], SENIORITY_ORDER[-1]

AGE_LABELS = {
    "Under 18 years old": "Moins de 18 ans",
    "18-24 years old": "18–24 ans",
    "25-34 years old": "25–34 ans",
    "35-44 years old": "35–44 ans",
    "45-54 years old": "45–54 ans",
    "55-64 years old": "55–64 ans",
    "65 years or older": "65 ans et +",
    # "Prefer not to say" → non renseigné
}

POSITION_LABELS = {
    "Individual contributor": "Contributeur individuel",
    "Individual contributor in a senior or staff-level role": "Contributeur senior / staff",
    "Both people manager and individual contributor": "Manager et contributeur",
    "People manager": "Manager",
}

ORG_SIZE_LABELS = {
    "Just me - I am a freelancer, sole proprietor, etc.": "Indépendant",
    "Less than 20 employees": "Moins de 100 salariés",
    "20 to 99 employees": "Moins de 100 salariés",
    "100 to 499 employees": "100 à 999 salariés",
    "500 to 999 employees": "100 à 999 salariés",
    "1,000 to 4,999 employees": "1 000 à 9 999 salariés",
    "5,000 to 9,999 employees": "1 000 à 9 999 salariés",
    "10,000 or more employees": "10 000 salariés et +",
    # "I don’t know" → non renseigné
}

# Libellé affiché → (colonne dérivée, ordre des groupes)
DIMENSIONS = {
    "Expérience professionnelle": ("seniority", SENIORITY_ORDER),
    "Âge": ("age_group", list(dict.fromkeys(AGE_LABELS.values()))),
    "Famille de métiers": ("role_family", None),
    "Position": ("position", list(POSITION_LABELS.values())),
    "Taille de l'entreprise": ("org_size", list(dict.fromkeys(ORG_SIZE_LABELS.values()))),
}

LEARN_AI_LABELS = {
    "Yes, both on my own and at work": "Oui, seul et au travail",
    "Yes, at work": "Oui, au travail",
    "Yes, on my own": "Oui, seul (hors travail)",
    "No": "Non",
}
LEARN_AT_WORK = ("Yes, both on my own and at work", "Yes, at work")

LEARN_HOW_LABELS = {
    "AI CodeGen tools or AI-enabled apps": "Avec les outils d'IA eux-mêmes",
    "Other online resources (e.g. standard search, forum, online community)": "Ressources en ligne, forums",
    "Technical documentation (is generated for/by the tool or system)": "Documentation technique",
    "Colleague or on-the-job training": "Collègues / formation sur le poste",
    "Videos (not associated with specific online course or certification)": "Vidéos",
    "Blogs or podcasts": "Blogs ou podcasts",
    "Online Courses or Certification (includes all media types)": "Cours en ligne / certifications",
    "Stack Overflow or Stack Exchange": "Stack Overflow",
    "Books / Physical media": "Livres",
    "School (i.e., University, College, etc)": "École / université",
    "Coding Bootcamp": "Bootcamp",
    "Games or coding challenges": "Jeux / défis de code",
    "Other, please specify": "Autre",
}

AVOID_LABELS = {
    "I do not avoid using AI at work or school": "N'évite pas l'IA",
    "Concern over losing job skills or training an AI to replace you": "Peur de perdre ses compétences",
    "Moral or ethical concerns": "Raisons morales ou éthiques",
    "Issues with privacy or security": "Confidentialité / sécurité",
    "Environmental concerns": "Raisons environnementales",
    "Difficulty or lack of training": "Difficulté / manque de formation",
    "Other, please specify:": "Autre",
}
AVOID_SKILLS = "Concern over losing job skills or training an AI to replace you"
AVOID_TRAINING = "Difficulty or lack of training"
NO_AVOID = "I do not avoid using AI at work or school"

FAVORABLE = ("Very favorable", "Somewhat favorable")
COMPLEX_GOOD = ("Very well at handling complex tasks", "Good, but not great at handling complex tasks")
COMPLEX_NO_OPINION = "I don't use AI tools for complex tasks / I don't know"

# Libellé → (colonne, dénominateur).
INDICATORS = {
    "Utilise l'IA": ("uses_ai", "développeurs pros ayant atteint la section IA"),
    "Usage quotidien de l'IA": ("uses_ai_daily", "développeurs pros ayant atteint la section IA"),
    "Se forme à l'IA": ("learns_ai", "répondants à la question sur l'apprentissage de l'IA"),
    "Se forme à l'IA au travail": ("learns_ai_at_work", "répondants à la question sur l'apprentissage de l'IA"),
    "Attitude favorable à l'IA": ("ai_favorable", "utilisateurs d'IA ayant donné leur attitude"),
    "Juge l'IA bonne sur les tâches complexes": ("ai_complex_good", "utilisateurs d'IA ayant un avis"),
    "N'évite pas l'IA": ("no_ai_avoidance", "répondants à la question sur l'évitement de l'IA"),
    "Évite l'IA par peur de perdre ses compétences": ("avoid_skill_loss", "répondants à la question sur l'évitement de l'IA"),
    "Évite l'IA faute de formation": ("avoid_lack_training", "répondants à la question sur l'évitement de l'IA"),
}
# Plus haut = défavorable.
NEGATIVE_INDICATORS = {"Évite l'IA par peur de perdre ses compétences", "Évite l'IA faute de formation"}


def _flag(condition: pd.Series, answered: pd.Series) -> pd.Series:
    """Booléen nullable : la condition là où la question a une réponse, <NA> ailleurs."""
    return condition.astype("boolean").where(answered, pd.NA)


def _ordered(values: pd.Series, order: list[str]) -> pd.Series:
    return pd.Categorical(values, categories=order, ordered=True)


def add_axe5_columns(population: pd.DataFrame) -> pd.DataFrame:
    """Ajoute les dimensions de profil et les indicateurs de l'axe 5."""
    df = add_role_family(population)

    df["seniority"] = _ordered(df["exp_group"].astype("object").map(SENIORITY), SENIORITY_ORDER)
    df["age_group"] = _ordered(df["Age"].map(AGE_LABELS), DIMENSIONS["Âge"][1])
    df["position"] = _ordered(df["ICorPM"].map(POSITION_LABELS), DIMENSIONS["Position"][1])
    df["org_size"] = _ordered(df["OrgSize"].map(ORG_SIZE_LABELS), DIMENSIONS["Taille de l'entreprise"][1])

    # Question posée à tous.
    learn = df["LearnAI"]
    df["learns_ai"] = _flag(learn.ne("No"), learn.notna())
    df["learns_ai_at_work"] = _flag(learn.isin(LEARN_AT_WORK), learn.notna())

    # Questions posées aux seuls utilisateurs d'IA.
    sentiment = df["AISentiment"]
    df["ai_favorable"] = _flag(sentiment.isin(FAVORABLE), sentiment.notna())
    complexity = df["AIComplex"]
    df["ai_complex_good"] = _flag(complexity.isin(COMPLEX_GOOD), complexity.notna() & complexity.ne(COMPLEX_NO_OPINION))

    # Choix unique.
    avoid = df["AIAvoid"]
    df["no_ai_avoidance"] = _flag(avoid.eq(NO_AVOID), avoid.notna())
    df["avoid_skill_loss"] = _flag(avoid.eq(AVOID_SKILLS), avoid.notna())
    df["avoid_lack_training"] = _flag(avoid.eq(AVOID_TRAINING), avoid.notna())
    return df


def overall_rates(data: pd.DataFrame, indicators: list[str] | None = None) -> pd.DataFrame:
    """Taux de chaque indicateur sur toute la population (référence des comparaisons)."""
    rows = {}
    for label in indicators or list(INDICATORS):
        column, _ = INDICATORS[label]
        answered = data[column].dropna()
        rows[label] = {"n": len(answered), "taux": answered.mean() if len(answered) else float("nan")}
    return pd.DataFrame(rows).T


def indicator_by_group(
    data: pd.DataFrame, indicator: str, dimension: str, min_n: int = MIN_GROUP_SIZE
) -> pd.DataFrame:
    """Taux d'un indicateur par groupe de profil (n, taux, IC95, masque), dans l'ordre logique."""
    column, _ = INDICATORS[indicator]
    group, order = DIMENSIONS[dimension]
    table = rate_by_group(data, column, group, min_n)
    if order:
        table = table.reindex([g for g in order if g in table.index])
    return table


def profile_matrix(
    data: pd.DataFrame,
    dimension: str,
    indicators: list[str] | None = None,
    min_n: int = MIN_GROUP_SIZE,
) -> tuple[pd.DataFrame, pd.Series]:
    """Matrice groupes × indicateurs (taux), cellules masquées (NaN) si dénominateur < min_n."""
    group, order = DIMENSIONS[dimension]
    columns = {}
    for label in indicators or list(INDICATORS):
        table = indicator_by_group(data, label, dimension, min_n)
        columns[label] = table["taux"].where(~table["masque"])
    matrix = pd.DataFrame(columns)
    sizes = data.groupby(group, observed=True).size()
    index = [g for g in (order or sizes.sort_values(ascending=False).index) if g in sizes.index]
    return matrix.reindex(index), sizes.reindex(index)


def gaps_vs_overall(matrix: pd.DataFrame, overall: pd.DataFrame) -> pd.DataFrame:
    """Écart de chaque groupe à la moyenne de la population, en points de pourcentage."""
    return (matrix - overall["taux"].reindex(matrix.columns)) * 100


def junior_senior_gap(data: pd.DataFrame, indicator: str, min_n: int = MIN_GROUP_SIZE) -> dict | None:
    """Comparaison juniors (0–5 ans) / seniors (20 ans et +) pour un indicateur."""
    table = indicator_by_group(data, indicator, "Expérience professionnelle", min_n)
    if JUNIOR not in table.index or SENIOR not in table.index:
        return None
    j, s = table.loc[JUNIOR], table.loc[SENIOR]
    if j["masque"] or s["masque"]:
        return None
    return {
        "junior": j["taux"], "junior_ic": (j["ic95_bas"], j["ic95_haut"]), "n_junior": int(j["n"]),
        "senior": s["taux"], "senior_ic": (s["ic95_bas"], s["ic95_haut"]), "n_senior": int(s["n"]),
        "ecart_points": (j["taux"] - s["taux"]) * 100,
        "chevauchement": not (j["ic95_haut"] < s["ic95_bas"] or s["ic95_haut"] < j["ic95_bas"]),
    }
