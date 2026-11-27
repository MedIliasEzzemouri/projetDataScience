"""Tests du socle commun sur un petit jeu de données fabriqué à la main."""

import pandas as pd
import pytest

from src.preparation_axes import (
    NO_AI_ANSWER,
    PRO_CODEMAIN,
    has_answer,
    population_label,
    prepare_survey,
    select_population,
    split_multiselect,
)

NAN = float("nan")


@pytest.fixture
def raw():
    rows = [
        # 0 : dev pro français, utilise l'IA tous les jours
        dict(CodeMain=PRO_CODEMAIN, Employment="Employed", Country="France",
             AISelect="AI coding assistants or coding agents;General-purpose AI chat tools",
             AIFreq_1="Daily", AIFreq_2="Weekly", WorkExp=1, YearsCode=3, AIToolCount=2),
        # 1 : dev pro français, n'utilise pas l'IA
        dict(CodeMain=PRO_CODEMAIN, Employment="Employed", Country="France",
             AISelect=NO_AI_ANSWER, WorkExp=25, YearsCode=30, AIToolCount=NAN),
        # 2 : dev pro allemand, réponse contradictoire, usage hebdomadaire
        dict(CodeMain=PRO_CODEMAIN, Employment="Independent contractor, freelancer, or self-employed",
             Country="Germany", AISelect=f"General-purpose AI chat tools;{NO_AI_ANSWER}",
             AIFreq_2="Weekly", WorkExp=100, YearsCode=8, AIToolCount=1e15),
        # 3 : dev pro américain qui a abandonné avant la section IA
        dict(CodeMain=PRO_CODEMAIN, Employment="Employed", Country="United States of America",
             AISelect=NAN, WorkExp=7, YearsCode=10),
        # 4 : étudiant français : hors population
        dict(CodeMain=PRO_CODEMAIN, Employment="Student", Country="France",
             AISelect="General-purpose AI chat tools", AIFreq_2="Daily", WorkExp=NAN),
        # 5 : manager français qui ne code pas en principal : hors population
        dict(CodeMain="I manage or support people who create code", Employment="Employed",
             Country="France", AISelect="General-purpose AI chat tools", WorkExp=15),
    ]
    df = pd.DataFrame(rows)
    for col in ["AIFreq_1", "AIFreq_2", "AIFreq_3", "AIFreq_4", "AIToolCount"]:
        if col not in df:
            df[col] = NAN
    return df


def test_split_multiselect_keeps_missing_as_nan():
    s = pd.Series(["A;B", NAN, "C"])
    out = split_multiselect(s)
    assert out[0] == ["A", "B"]
    assert pd.isna(out[1])
    assert out[2] == ["C"]


def test_has_answer_is_exact_not_substring():
    s = pd.Series(["Google AI;Go", "Google AI", NAN])
    assert has_answer(s, "Go").tolist() == [True, False, False]


def test_population_flags(raw):
    df = prepare_survey(raw)
    assert df["is_pro_dev"].tolist() == [True, True, True, True, False, False]
    assert df["in_ai_section"].tolist() == [True, True, True, False, True, True]


def test_ai_flags_and_contradictions(raw):
    df = prepare_survey(raw)
    assert df.loc[0, "uses_ai"] and df.loc[0, "uses_ai_daily"]
    assert not df.loc[1, "uses_ai"] and not df.loc[1, "uses_ai_daily"]
    # contradictoire : un outil coché → compté comme utilisateur, mais repéré
    assert df.loc[2, "uses_ai"] and df.loc[2, "ai_answer_contradictory"]
    # hors section IA : ni oui ni non
    assert pd.isna(df.loc[3, "uses_ai"]) and pd.isna(df.loc[3, "uses_ai_daily"])


def test_numeric_cleaning(raw):
    df = prepare_survey(raw)
    assert pd.isna(df.loc[2, "WorkExp"])       # 100 ans d'expérience → NaN
    assert pd.isna(df.loc[2, "AIToolCount"])   # 10^15 outils → NaN
    assert df.loc[0, "AIToolCount"] == 2


def test_experience_groups(raw):
    df = prepare_survey(raw)
    assert df.loc[0, "exp_group"] == "0–2"
    assert df.loc[1, "exp_group"] == "20+"
    assert df.loc[3, "exp_group"] == "6–10"


def test_select_population_by_zone(raw):
    df = prepare_survey(raw)
    assert list(select_population(df, "France").index) == [0, 1]
    assert list(select_population(df, "Europe").index) == [0, 1, 2]
    assert list(select_population(df, "Monde").index) == [0, 1, 2]
    # sans la restriction à la section IA, l'abandon (ligne 3) revient
    assert list(select_population(df, "Monde", ai_section_only=False).index) == [0, 1, 2, 3]
    with pytest.raises(ValueError):
        select_population(df, "Asie")


def test_adoption_rate_denominator(raw):
    """Le taux d'adoption se calcule sur les répondants de la section IA uniquement."""
    pop = select_population(prepare_survey(raw), "Monde")
    assert pop["uses_ai"].mean() == pytest.approx(2 / 3)


def test_population_label():
    label = population_label(437, "France")
    assert "France" in label and "2026" in label and "437" in label
