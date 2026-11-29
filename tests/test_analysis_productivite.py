"""Tests unitaires pour src/analysis_productivite.py."""

import numpy as np
import pandas as pd

from src.analysis_productivite import (
    analyser_contribution_ia_jobease,
    analyser_jobease,
    analyser_satisfaction_taches,
    analyser_utilite_par_segment,
    analyser_utilite_taches,
    ajouter_dimensions_productivite,
    calculer_kpi_productivite,
)


def _jeu_test():
    n = 35
    return pd.DataFrame({
        "ResponseId": range(1, n + 1),
        "Country": ["France"] * n,
        "CodeMain": ["I create code as a primary part of my job"] * n,
        "WorkExp": [1.0] * 15 + [8.0] * 15 + [85.0] * 5,
        "OrgSize": ["20 to 99 employees"] * 20 + ["10,000 or more employees"] * 15,
        "ICorPM": ["Individual contributor"] * n,
        "Adoption_IA": ["Utilisateur"] * n,
        "Frequence_renseignee": [True] * n,
        "Usage_quotidien_IA": [True] * 25 + [False] * 10,
        "AIImpact_1": ["Very useful"] * 10 + ["Useful"] * 10 + ["No strong opinion"] * 5 + ["More impractical than useful, not useful"] * 5 + ["Not applicable"] * 5,
        "AIImpact_2": ["Very useful"] * 30 + [np.nan] * 5,
        "AIImpact_3": ["Useful"] * 35,
        "AIImpact_4": ["Very useful"] * 35,
        "AIImpact_5": ["Useful"] * 35,
        "AIImpact_6": ["No strong opinion"] * 35,
        "AIImpact_7": ["More impractical than useful, not useful"] * 35,
        "AISat_1": ["Greatly improved"] * 10 + ["Somewhat improved"] * 10 + ["No change"] * 10 + ["Somewhat decreased"] * 5,
        "AISat_2": ["Somewhat improved"] * 35,
        "AISat_3": ["No change"] * 35,
        "AISat_4": ["Greatly improved"] * 35,
        "AISat_5": ["Somewhat improved"] * 35,
        "AISat_6": ["No change"] * 35,
        "AISat_7": ["Greatly decreased"] * 35,
        "JobEase": ["Access to the right tools or platforms"] * 20 + ["Clear priorities or requirements"] * 15,
        "JobEaseAI_1": ["Yes, AI or AI agents were the main reason"] * 10 + [np.nan] * 25,
        "JobEaseAI_2": ["No, AI or AI agents were not a reason"] * 10 + [np.nan] * 25,
        "JobEaseAI_3": [np.nan] * n,
        "JobEaseAI_4": [np.nan] * n,
        "JobEaseAI_5": [np.nan] * n,
        "JobEaseAI_6": [np.nan] * n,
        "JobEaseAI_7": [np.nan] * n,
        "JobEaseAI_8": [np.nan] * n,
    })


def test_dimensions_productivite_et_valeurs_aberrantes():
    df = ajouter_dimensions_productivite(_jeu_test())
    assert df["Tranche_experience"].isna().sum() == 5
    assert (df["Taille_entreprise"] == "20-99 sal.").sum() == 20
    assert (df["Frequence_usage"] == "Usage quotidien").sum() == 25


def test_utilite_exclut_not_applicable():
    df = ajouter_dimensions_productivite(_jeu_test())
    util = analyser_utilite_taches(df).set_index("Tache")
    # AIImpact_1 (Design) : 35 lignes dont 5 "Not applicable" -> N = 30, 20 positifs -> 66.7 %
    assert util.loc["Design", "N"] == 30
    assert util.loc["Design", "Taux_positif"] == 66.7


def test_satisfaction_solde_net():
    df = ajouter_dimensions_productivite(_jeu_test())
    sat = analyser_satisfaction_taches(df).set_index("Tache")
    assert sat.loc["Design", "N"] == 35
    assert sat.loc["Design", "Taux_ameliore"] > sat.loc["Design", "Taux_diminue"]
    assert sat.loc["Design", "Solde_net"] > 0


def test_masquage_petits_effectifs():
    df = ajouter_dimensions_productivite(_jeu_test())
    table, sizes = analyser_utilite_par_segment(df, "Tranche_experience", min_n=30)
    assert sizes["0-2 ans"] == 15
    assert table.loc["0-2 ans"].isna().all()


def test_jobease_et_kpi():
    df = ajouter_dimensions_productivite(_jeu_test())
    je, n_je = analyser_jobease(df)
    je_ai, n_je_ai = analyser_contribution_ia_jobease(df)
    kpi = calculer_kpi_productivite(df)
    assert n_je == 35
    assert n_je_ai == 20
    assert je["Part"].sum() == 100.0
    assert je_ai["Part"].sum() == 100.0
    assert kpi["population"] == 35