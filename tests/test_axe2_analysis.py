"""Tests de la logique de l'axe 2 sur des données fabriquées à la main."""

import numpy as np
import pandas as pd
import pytest

from src.axe2_analysis import (
    add_role_family,
    ai_users,
    compare_zones,
    multiselect_shares,
    shares_by_group,
    single_choice_shares,
    tool_retention,
    wilson_interval,
)

NAN = float("nan")


@pytest.fixture
def users():
    return pd.DataFrame({
        "uses_ai": pd.array([True, True, True, True, False], dtype="boolean"),
        "Tools": ["A;B", "A", "B;C", NAN, NAN],
        "Want": ["A", "B", "C", "A", NAN],
        "Role": ["Developer, back-end", "Developer, back-end", "Student", NAN, "Data scientist"],
        "Freq": ["x", "y", "x", NAN, NAN],
    })


def test_ai_users_drops_non_users(users):
    assert len(ai_users(users)) == 4


def test_multiselect_denominator_is_respondents_to_question(users):
    table, n = multiselect_shares(users, "Tools")
    assert n == 3                                  # la ligne vide ne compte pas
    assert table.loc["A", "part"] == pytest.approx(2 / 3)
    assert table.loc["C", "effectif"] == 1
    assert table["part"].sum() > 1                 # choix multiples : > 100 %


def test_labels_are_translated(users):
    table, _ = multiselect_shares(users, "Tools", labels={"A": "Outil A"})
    assert "Outil A" in table.index


def test_single_choice_sums_to_one(users):
    table, n = single_choice_shares(users, "Freq", order=["x", "y", "z"])
    assert n == 3
    assert table["part"].sum() == pytest.approx(1)
    assert table.loc["z", "effectif"] == 0


def test_wilson_interval_contains_proportion_and_stays_in_0_1():
    low, high = wilson_interval(73, 100)
    assert low < 0.73 < high
    low, high = wilson_interval(0, 10)
    assert low == pytest.approx(0, abs=1e-12) and 0 < high < 1
    assert all(np.isnan(wilson_interval(0, 0)))


def test_compare_zones_aligns_options(users):
    wide, sizes = compare_zones({"Z1": users.iloc[:2], "Z2": users}, "Tools", top=None)
    assert sizes == {"Z1": 2, "Z2": 3}
    assert wide.loc["C", "Z1"] == 0               # absent de Z1 → 0 %, pas NaN


def test_role_family_and_masking_small_groups(users):
    d = add_role_family(users)
    assert d["role_family"].tolist() == ["Back-end", "Back-end", "Autres", "Autres", "Data & IA"]
    table, sizes = shares_by_group(d, "Tools", "role_family", ["A", "B"], min_n=2)
    assert sizes["Back-end"] == 2 and sizes["Autres"] == 1
    assert table.loc["Back-end", "A"] == 1.0
    assert np.isnan(table.loc["Autres", "A"])      # 1 répondant < 2 → masqué


def test_retention(users):
    table = tool_retention(users, "Tools", "Want", min_users=1)
    # A : utilisé par lignes 0 et 1, voulu par la ligne 0 seulement → 50 %
    assert table.loc["A", "veulent_continuer"] == pytest.approx(0.5)
    assert table.loc["C", "veulent_continuer"] == pytest.approx(1.0)
    assert tool_retention(users, "Tools", "Want", min_users=99).empty


def test_filter_profiles(users):
    from src.axe2_analysis import filter_profiles

    d = add_role_family(users).assign(exp_group=["0–2", "20+", "0–2", NAN, "3–5"])
    assert len(filter_profiles(d)) == 5                                   # pas de filtre
    assert len(filter_profiles(d, role_families=["Back-end"])) == 2
    assert len(filter_profiles(d, role_families=["Back-end"], exp_groups=["0–2"])) == 1
