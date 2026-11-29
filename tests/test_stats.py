"""Tests des statistiques par groupe utilisées par l'axe 5."""

import numpy as np
import pandas as pd
import pytest

from src.stats import distribution_by_group, rate_by_group


@pytest.fixture
def data():
    return pd.DataFrame({
        "group": ["A", "A", "A", "B", "B", None],
        # <NA> = hors dénominateur (question non posée)
        "flag": pd.array([True, False, True, True, pd.NA, True], dtype="boolean"),
        "answer": ["x", "y", "x", "y", None, "x"],
    })


def test_rate_by_group_uses_only_answered_rows(data):
    table = rate_by_group(data, "flag", "group", min_n=2)
    assert table.loc["A", "n"] == 3 and table.loc["A", "effectif"] == 2
    assert table.loc["A", "taux"] == pytest.approx(2 / 3)
    assert table.loc["B", "n"] == 1                     # la ligne <NA> est exclue
    assert table.loc["B", "masque"] and not table.loc["A", "masque"]
    assert table.loc["A", "ic95_bas"] < 2 / 3 < table.loc["A", "ic95_haut"]


def test_distribution_by_group_rows_sum_to_one_and_masks(data):
    table, sizes = distribution_by_group(data, "answer", "group", order=["x", "y", "z"],
                                         labels={"x": "X"}, min_n=2)
    assert list(table.columns) == ["X", "y", "z"]
    assert table.loc["A"].sum() == pytest.approx(1)
    assert table.loc["A", "X"] == pytest.approx(2 / 3)
    assert sizes["B"] == 1 and table.loc["B"].isna().all()
