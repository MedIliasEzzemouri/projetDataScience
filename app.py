import pandas as pd
import streamlit as st

from src.data_loader import charger_donnees
from src.preprocessing import preparer_donnees
from src.filters import filtrer_zone
from src.analysis import calculer_kpi, comparer_zones
from src.visualizations import (
    graphique_adoption,
    graphique_repartition,
    graphique_quotidien
)


# Configuration de la page
st.set_page_config(
    page_title="AI Developer Insights 2026",
    page_icon="🤖",
    layout="wide"
)


# Chargement des données en cache
@st.cache_data
def obtenir_donnees():
    return preparer_donnees(charger_donnees())


def formater_taux(valeur):
    if pd.isna(valeur):
        return "N/D"

    return f"{valeur:.2f} %"


df = obtenir_donnees()


# Menu latéral
st.sidebar.title("AI Developer Insights")

if "zone" not in st.session_state:
    st.session_state["zone"] = "France"

zone = st.sidebar.selectbox(
    "Zone géographique",
    ["France", "Europe", "Monde"],
    key="zone"
)

population = filtrer_zone(df, zone)

kpi = calculer_kpi(population)
comparaison = comparer_zones(df)


# En-tête
st.title("🤖 AI Developer Insights 2026")

st.subheader(
    "Comprendre et accompagner l'adoption de l'IA"
)

st.markdown("""
**Commanditaire :** Une ESN française.

**Problématique :** Comment une ESN française
peut-elle accompagner efficacement l'adoption
de l'intelligence artificielle auprès de ses
développeurs ?
""")

st.divider()


# Indicateurs principaux
st.header(f"Chiffres clés — {zone}")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Répondants professionnels",
        kpi["population"]
    )

with col2:
    st.metric(
        "Taux d'adoption",
        formater_taux(kpi["taux_adoption"])
    )
    st.caption(
        f"N = {kpi['reponses_valides']} réponses valides"
    )

with col3:
    st.metric(
        "Utilisateurs de l'IA",
        kpi["utilisateurs"]
    )
    st.caption(
        f"N = {kpi['reponses_valides']} réponses valides"
    )

with col4:
    st.metric(
        "Utilisation quotidienne",
        formater_taux(kpi["taux_quotidien"])
    )
    st.caption(
        f"N = {kpi['frequences_valides']} utilisateurs "
        "avec fréquence renseignée"
    )

st.caption(
    f"Population : développeurs professionnels — "
    f"{zone} — Enquête 2026."
)

st.divider()


# Graphiques
st.header("Adoption de l'intelligence artificielle")

col1, col2 = st.columns(2)

with col1:

    st.plotly_chart(
        graphique_adoption(comparaison),
        width="stretch"
    )

    effectifs = " | ".join(
        f"{ligne.Zone} : N={ligne.Reponses_valides}"
        for ligne in comparaison.itertuples()
    )

    st.caption(
        "2026 — Développeurs professionnels — "
        "Réponses valides : " + effectifs
    )

with col2:

    if population.empty:
        st.info("Aucun répondant dans cette population.")
    else:
        st.plotly_chart(
            graphique_repartition(population),
            width="stretch"
        )

    st.caption(
        f"2026 — {zone} — Développeurs professionnels "
        f"— N = {len(population)}"
    )


# Utilisation quotidienne
st.plotly_chart(
    graphique_quotidien(comparaison),
    width="stretch"
)

effectifs_frequence = " | ".join(
    f"{ligne.Zone} : N={ligne.Frequences_valides}"
    for ligne in comparaison.itertuples()
)

st.caption(
    "2026 — Développeurs professionnels utilisateurs "
    "de l'IA avec fréquence renseignée — "
    + effectifs_frequence
)


# Interprétation
st.divider()

st.header("Premiers enseignements pour notre ESN")

st.markdown("""
L'adoption de l'IA observée chez les répondants
professionnels français est inférieure à celle
observée en Europe et dans le monde.

Notre commanditaire pourrait approfondir les
freins à l'adoption et identifier les besoins
de formation et d'accompagnement.
""")


# Limites méthodologiques
with st.expander("Méthodologie et limites de l'étude"):

    st.markdown("""
    - L'enquête repose sur des répondants volontaires.
    - Les résultats ne sont pas nécessairement représentatifs
      de tous les développeurs.
    - Les réponses manquantes et contradictoires sont
      exclues du calcul du taux d'adoption.
    - L'utilisation quotidienne est calculée parmi
      les utilisateurs ayant renseigné leur fréquence.
    - La France est incluse dans l'Europe et dans le monde.
    - Les graphiques comparatifs présentent toujours
      les trois zones, indépendamment du filtre sélectionné.
    """)

st.divider()

st.caption(
    "Source : Stack Overflow Developer Survey 2026"
)