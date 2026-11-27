"""Préparation des données et population. Sans Streamlit.

Population : codeurs à titre principal, salariés ou indépendants.
Statistiques IA : seulement ceux qui ont atteint la section IA (43 % abandonnent avant).
"""

from __future__ import annotations

import pandas as pd

SURVEY_YEAR = 2026

# Libellés exacts du fichier.
PRO_CODEMAIN = "I create code as a primary part of my job"
PRO_EMPLOYMENT = (
    "Employed",
    "Independent contractor, freelancer, or self-employed",
)
# Apostrophe typographique ’, pas '.
NO_AI_ANSWER = "I don’t use AI tools"
DAILY_ANSWER = "Daily"
AI_FREQ_COLUMNS = ["AIFreq_1", "AIFreq_2", "AIFreq_3", "AIFreq_4"]

# Géographie : France ⊂ Europe ⊂ Monde
FRANCE = "France"
ZONES = ("France", "Europe", "Monde")

# Europe géographique. Turquie et Caucase exclus.
EUROPE_COUNTRIES = frozenset({
    "Albania", "Andorra", "Austria", "Belarus", "Belgium",
    "Bosnia and Herzegovina", "Bulgaria", "Croatia", "Cyprus", "Czech Republic",
    "Denmark", "Estonia", "Finland", "France", "Germany", "Greece", "Hungary",
    "Iceland", "Ireland", "Italy", "Kosovo", "Latvia", "Lithuania", "Luxembourg",
    "Malta", "Moldova", "Republic of Moldova", "Monaco", "Montenegro",
    "Netherlands", "Republic of North Macedonia", "Norway", "Poland", "Portugal",
    "Romania", "Russian Federation", "San Marino", "Serbia", "Slovakia",
    "Slovenia", "Spain", "Sweden", "Switzerland", "Ukraine",
    "United Kingdom of Great Britain and Northern Ireland",
})

EXPERIENCE_BINS = [0, 2, 5, 10, 20, 60]  # intervalles (0,2], (2,5], …
EXPERIENCE_LABELS = ["0–2", "3–5", "6–10", "11–20", "20+"]

# Au-delà : valeur aberrante.
MAX_YEARS = 60  # WorkExp, YearsCode
MAX_AI_TOOL_COUNT = 50  # AIToolCount

# En dessous : pourcentage non affiché.
MIN_GROUP_SIZE = 30

# 41 rôles regroupés en familles. Rôles non listés : « Autres ».
ROLE_FAMILIES = {
    "Developer, full-stack": "Full-stack",
    "Developer, back-end": "Back-end",
    "Developer, front-end": "Front-end / mobile",
    "Developer, mobile": "Front-end / mobile",
    "Developer, desktop or enterprise applications": "Desktop / embarqué / jeu",
    "Developer, embedded applications or devices": "Desktop / embarqué / jeu",
    "Developer, game or graphics": "Desktop / embarqué / jeu",
    "Hardware engineer": "Desktop / embarqué / jeu",
    "Data engineer": "Data & IA",
    "Data scientist": "Data & IA",
    "AI/ML engineer": "Data & IA",
    "Applied scientist": "Data & IA",
    "Developer, AI apps or physical AI": "Data & IA",
    "Data or business analyst": "Data & IA",
    "Database administrator or engineer": "Data & IA",
    "DevOps engineer or professional": "Cloud, DevOps & sécurité",
    "Cloud infrastructure engineer": "Cloud, DevOps & sécurité",
    "Site reliability engineer": "Cloud, DevOps & sécurité",
    "Platform engineer": "Cloud, DevOps & sécurité",
    "System administrator": "Cloud, DevOps & sécurité",
    "Cybersecurity or InfoSec professional": "Cloud, DevOps & sécurité",
    "Architect, software or solutions": "Architecture & management",
    "Engineering manager": "Architecture & management",
    "Senior executive (C-suite, VP, etc.)": "Architecture & management",
    "Founder or entrepreneur": "Architecture & management",
    "Project manager": "Architecture & management",
    "Product manager": "Architecture & management",
}
OTHER_ROLES = "Autres"


def split_multiselect(series: pd.Series) -> pd.Series:
    """Transforme "A;B;C" en ["A", "B", "C"] ; une case vide reste NaN."""
    return series.str.split(";").map(
        lambda items: [x.strip() for x in items if x.strip()],
        na_action="ignore",
    )


def has_answer(series: pd.Series, answer: str) -> pd.Series:
    """Vrai si `answer` fait partie des réponses cochées (comparaison exacte)."""
    return split_multiselect(series).map(lambda items: answer in items, na_action="ignore").fillna(False).astype(bool)


def clean_numeric(df: pd.DataFrame) -> pd.DataFrame:
    """Met à NaN les valeurs numériques invraisemblables (sans supprimer la ligne)."""
    df = df.copy()
    for col in ("WorkExp", "YearsCode"):
        df[col] = pd.to_numeric(df[col], errors="coerce").where(lambda s: s <= MAX_YEARS)
    df["AIToolCount"] = pd.to_numeric(df["AIToolCount"], errors="coerce").where(
        lambda s: s <= MAX_AI_TOOL_COUNT
    )
    return df


def add_population_flags(df: pd.DataFrame) -> pd.DataFrame:
    """Ajoute is_pro_dev (population de base) et in_ai_section (a atteint la section IA)."""
    df = df.copy()
    df["is_pro_dev"] = df["CodeMain"].eq(PRO_CODEMAIN) & df["Employment"].isin(PRO_EMPLOYMENT)
    df["in_ai_section"] = df["AISelect"].notna()
    return df


def add_ai_flags(df: pd.DataFrame) -> pd.DataFrame:
    """Ajoute les indicateurs d'usage de l'IA."""
    df = df.copy()
    answers = split_multiselect(df["AISelect"])
    tools = answers.map(lambda items: [x for x in items if x != NO_AI_ANSWER], na_action="ignore")
    said_no_ai = answers.map(lambda items: NO_AI_ANSWER in items, na_action="ignore")

    in_section = df["AISelect"].notna()
    uses_ai = tools.map(lambda items: len(items) > 0, na_action="ignore")
    df["uses_ai"] = uses_ai.astype("boolean")
    df["ai_answer_contradictory"] = (uses_ai.fillna(False) & said_no_ai.fillna(False)).astype(bool)

    daily = df[AI_FREQ_COLUMNS].eq(DAILY_ANSWER).any(axis=1)
    df["uses_ai_daily"] = daily.astype("boolean").where(in_section, pd.NA)
    return df


def add_profile_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Ajoute la tranche d'expérience professionnelle (catégorie ordonnée)."""
    df = df.copy()
    df["exp_group"] = pd.cut(
        df["WorkExp"], bins=EXPERIENCE_BINS, labels=EXPERIENCE_LABELS, ordered=True
    )
    return df


def add_geography(df: pd.DataFrame) -> pd.DataFrame:
    """Ajoute is_france et is_europe (le Monde = Country renseigné)."""
    df = df.copy()
    df["is_france"] = df["Country"].eq(FRANCE)
    df["is_europe"] = df["Country"].isin(EUROPE_COUNTRIES)
    return df


def prepare_survey(raw: pd.DataFrame) -> pd.DataFrame:
    """Pipeline complet : fichier brut → données prêtes pour les analyses."""
    df = clean_numeric(raw)
    df = add_population_flags(df)
    df = add_ai_flags(df)
    df = add_profile_columns(df)
    df = add_geography(df)
    df["survey_year"] = SURVEY_YEAR
    return df


def add_role_family(df: pd.DataFrame) -> pd.DataFrame:
    """Ajoute role_family ; les rôles non regroupés ou manquants vont dans "Autres"."""
    return df.assign(role_family=df["Role"].map(ROLE_FAMILIES).fillna(OTHER_ROLES))


def role_family_options() -> list[str]:
    """Familles de métiers proposées dans les filtres, dans un ordre stable."""
    return sorted(set(ROLE_FAMILIES.values())) + [OTHER_ROLES]


def filter_profiles(
    df: pd.DataFrame,
    role_families: list[str] | None = None,
    exp_groups: list[str] | None = None,
) -> pd.DataFrame:
    """Restreint aux familles de métiers et tranches d'expérience choisies."""
    out = df
    if role_families:
        out = out[out["role_family"].isin(role_families)]
    if exp_groups:
        out = out[out["exp_group"].isin(exp_groups)]
    return out


def filter_zone(df: pd.DataFrame, zone: str) -> pd.DataFrame:
    """Restreint à une zone : "France", "Europe" ou "Monde"."""
    if zone == "France":
        return df[df["is_france"]]
    if zone == "Europe":
        return df[df["is_europe"]]
    if zone == "Monde":
        return df[df["Country"].notna()]
    raise ValueError(f"Zone inconnue : {zone!r}. Valeurs possibles : {ZONES}")


def select_population(df: pd.DataFrame, zone: str = "Monde", ai_section_only: bool = True) -> pd.DataFrame:
    """Développeurs professionnels d'une zone."""
    pop = filter_zone(df[df["is_pro_dev"]], zone)
    if ai_section_only:
        pop = pop[pop["in_ai_section"]]
    return pop


def population_label(
    n: int,
    zone: str,
    who: str = "développeurs professionnels",
    year: int = SURVEY_YEAR,
) -> str:
    """Texte affiché sous chaque figure : qui, quelle année, combien de répondants."""
    return f"Population : {who} · {zone} · enquête Stack Overflow {year} · n = {n:,} répondants".replace(",", " ")
