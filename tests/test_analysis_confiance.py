import pandas as pd
import pytest

from src.analysis_confiance import (
    calculer_evitement,
    croiser,
    repartition,
    repartition_motifs
)


def test_repartition_exclut_les_non_reponses_et_somme_100():
    df = pd.DataFrame({
        "AITrust": [
            "I trust it when I can easily verify the output",
            "I trust it when I can easily verify the output",
            "I do not trust it for most work tasks",
            "Not sure / I do not use AI tools",
            None
        ]
    })

    table, total = repartition(df, "AITrust")

    assert total == 3
    assert table["Part"].sum() == pytest.approx(100.0, abs=0.2)


def test_calculer_evitement():
    df = pd.DataFrame({
        "AIAvoid": [
            "I do not avoid using AI at work or school",
            "Moral or ethical concerns",
            None
        ]
    })

    resultat = calculer_evitement(df)

    assert resultat["repondants"] == 2
    assert resultat["evitent"] == 1
    assert resultat["part"] == 50.0


def test_repartition_motifs_exclut_ceux_qui_n_evitent_pas():
    df = pd.DataFrame({
        "AIAvoid": [
            "I do not avoid using AI at work or school",
            "Moral or ethical concerns",
            "Issues with privacy or security",
            None
        ]
    })

    table, total = repartition_motifs(df)

    assert total == 2
    assert list(table["Part"]) == [50.0, 50.0]


def test_croiser_masque_les_petits_segments():
    df = pd.DataFrame({
        "AITrust": [
            "I trust it when I can easily verify the output",
            "I do not trust it for most work tasks",
            "I trust it when I can easily verify the output",
            "I do not trust it for most work tasks"
        ],
        "Anciennete": ["A", "A", "A", "B"]
    })

    table, effectifs, total = croiser(
        df, "AITrust", "Anciennete", effectif_min=2
    )

    assert list(table.index) == ["A"]
    assert total == 3
    assert table.loc["A"].sum() == pytest.approx(100.0, abs=0.2)