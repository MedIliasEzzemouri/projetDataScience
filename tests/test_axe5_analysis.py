"""Tests de la logique de l'axe 5 sur des données fabriquées à la main."""

import numpy as np
import pandas as pd
import pytest

from src.axe5_analysis import (
    JUNIOR,
    SENIOR,
    add_axe5_columns,
    gaps_vs_overall,
    indicator_by_group,
    junior_senior_gap,
    overall_rates,
    profile_matrix,
)

NAN = float("nan")


def make_population(n_junior=4, n_senior=4):
    """Juniors : n'utilisent pas l'IA, ne se forment pas ; seniors : l'inverse."""
    rows = []
    for _ in range(n_junior):
        rows.append(dict(exp_group="0–2", Age="18-24 years old", ICorPM="Individual contributor",
                         OrgSize="20 to 99 employees", Role="Developer, back-end",
                         uses_ai=False, uses_ai_daily=False, LearnAI="No", AISentiment=NAN, AIComplex=NAN,
                         AIAvoid="Concern over losing job skills or training an AI to replace you"))
    for _ in range(n_senior):
        rows.append(dict(exp_group="20+", Age="45-54 years old", ICorPM="People manager",
                         OrgSize="I don’t know", Role="Architect, software or solutions",
                         uses_ai=True, uses_ai_daily=True, LearnAI="Yes, at work",
                         AISentiment="Very favorable",
                         AIComplex="I don't use AI tools for complex tasks / I don't know",
                         AIAvoid="I do not avoid using AI at work or school"))
    df = pd.DataFrame(rows)
    df["exp_group"] = pd.Categorical(df["exp_group"], categories=["0–2", "3–5", "6–10", "11–20", "20+"], ordered=True)
    for col in ("uses_ai", "uses_ai_daily"):
        df[col] = df[col].astype("boolean")
    return add_axe5_columns(df)


def test_profile_columns_are_translated_and_grouped():
    df = make_population(1, 1)
    assert df["seniority"].tolist() == [JUNIOR, SENIOR]
    assert df["age_group"].tolist() == ["18–24 ans", "45–54 ans"]
    assert df["position"].tolist() == ["Contributeur individuel", "Manager"]
    assert df["org_size"].iloc[0] == "Moins de 100 salariés"
    assert pd.isna(df["org_size"].iloc[1])            # « I don’t know » → non renseigné
    assert df["role_family"].tolist() == ["Back-end", "Architecture & management"]


def test_indicator_denominators():
    df = make_population(1, 1)
    assert df["learns_ai"].tolist() == [False, True]
    assert df["learns_ai_at_work"].tolist() == [False, True]
    # attitude : question non posée au junior non-utilisateur → hors dénominateur
    assert pd.isna(df.loc[0, "ai_favorable"]) and df.loc[1, "ai_favorable"]
    # « je n'utilise pas l'IA pour des tâches complexes / je ne sais pas » → pas un avis
    assert df["ai_complex_good"].isna().all()
    assert df.loc[0, "avoid_skill_loss"] and not df.loc[1, "avoid_skill_loss"]


def test_indicator_by_group_order_and_masking():
    df = make_population(4, 2)
    table = indicator_by_group(df, "Utilise l'IA", "Expérience professionnelle", min_n=3)
    assert list(table.index) == [JUNIOR, SENIOR]
    assert table.loc[JUNIOR, "taux"] == 0 and not table.loc[JUNIOR, "masque"]
    assert table.loc[SENIOR, "masque"]                  # 2 répondants < 3


def test_profile_matrix_and_gaps():
    df = make_population(4, 4)
    matrix, sizes = profile_matrix(df, "Expérience professionnelle", ["Utilise l'IA", "Se forme à l'IA"], min_n=1)
    assert matrix.loc[JUNIOR, "Utilise l'IA"] == 0 and matrix.loc[SENIOR, "Se forme à l'IA"] == 1
    assert sizes.tolist() == [4, 4]
    overall = overall_rates(df, ["Utilise l'IA", "Se forme à l'IA"])
    assert overall.loc["Utilise l'IA", "taux"] == pytest.approx(0.5)
    gaps = gaps_vs_overall(matrix, overall)
    assert gaps.loc[JUNIOR, "Utilise l'IA"] == pytest.approx(-50)


def test_junior_senior_gap():
    gap = junior_senior_gap(make_population(40, 40), "Usage quotidien de l'IA")
    assert gap["ecart_points"] == pytest.approx(-100)
    assert gap["n_junior"] == 40 and not gap["chevauchement"]
    assert junior_senior_gap(make_population(5, 5), "Usage quotidien de l'IA") is None   # n < 30
    assert np.isnan(overall_rates(make_population(1, 1), ["Juge l'IA bonne sur les tâches complexes"]).iloc[0]["taux"])
