import pandas as pd
import pytest

from src.preprocessing import classer_adoption

from src.analysis import (
    calculer_taux_adoption,
    calculer_taux_quotidien
)

from src.filters import filtrer_zone


def test_utilisateur():
    assert classer_adoption("AI coding assistant") == "Utilisateur"


def test_non_utilisateur():
    assert classer_adoption("I don't use AI tools") == "Non-utilisateur"


def test_reponse_manquante():
    assert classer_adoption(None) == "Sans réponse"


def test_reponse_contradictoire():
    reponse = "AI coding assistant;I don't use AI tools"

    assert classer_adoption(reponse) == "Réponse contradictoire"


def test_taux_adoption():
    df = pd.DataFrame({
        "Adoption_IA": [
            "Utilisateur",
            "Utilisateur",
            "Utilisateur",
            "Non-utilisateur",
            "Sans réponse",
            "Réponse contradictoire"
        ]
    })

    assert calculer_taux_adoption(df) == 75.0


def test_taux_quotidien():
    df = pd.DataFrame({
        "Adoption_IA": [
            "Utilisateur",
            "Utilisateur",
            "Utilisateur",
            "Non-utilisateur"
        ],
        "Frequence_renseignee": [
            True, True, False, False
        ],
        "Usage_quotidien_IA": [
            True, False, False, False
        ]
    })

    assert calculer_taux_quotidien(df) == 50.0


def test_population_vide():
    df = pd.DataFrame({
        "Adoption_IA": []
    })

    assert pd.isna(calculer_taux_adoption(df))


def test_filtre_france():
    df = pd.DataFrame({
        "Country": ["France", "Germany", "Canada"]
    })

    assert len(filtrer_zone(df, "France")) == 1


def test_filtre_europe():
    df = pd.DataFrame({
        "Country": ["France", "Germany", "Canada"]
    })

    assert len(filtrer_zone(df, "Europe")) == 2


def test_filtre_monde():
    df = pd.DataFrame({
        "Country": ["France", "Germany", "Canada"]
    })

    assert len(filtrer_zone(df, "Monde")) == 3


def test_zone_inconnue():
    df = pd.DataFrame({
        "Country": ["France"]
    })

    with pytest.raises(ValueError):
        filtrer_zone(df, "Mars")