from src.analysis import analyser_temps_ia
from src.visualizations import graphique_temps_ia

from src.filters import (
    ajouter_experience,
    filtrer_experience,
    TRANCHES_EXPERIENCE
)

from src.analysis import analyser_experience

from src.visualizations import graphique_experience
import pandas as pd
import streamlit as st

from src.data_loader import charger_donnees
from src.preprocessing import preparer_donnees
from src.filters import filtrer_zone

from src.analysis import (
    calculer_kpi,
    comparer_zones,
    analyser_frequences,
    analyser_perspectives
)

from src.visualizations import (
    graphique_adoption,
    graphique_repartition,
    graphique_quotidien,
    graphique_frequences,
    graphique_perspectives
)


# Configuration de la page
st.set_page_config(
    page_title="Adoption de l'IA",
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


df = ajouter_experience(obtenir_donnees())


# TITRE
st.title("🤖 Axe 1 — Adoption de l'intelligence artificielle")

st.markdown("""
Cette analyse permet de comprendre comment les développeurs
professionnels adoptent les outils d'intelligence artificielle,
à quelle fréquence ils les utilisent et comment leurs usages
pourraient évoluer.
""")


# FILTRES
st.sidebar.header("Filtres d'analyse")

zone = st.sidebar.selectbox(
    "Zone géographique",
    ["France", "Europe", "Monde"],
    key="zone_adoption"
)

population = filtrer_zone(df, zone)
tranches = st.sidebar.multiselect(
    "Expérience professionnelle",
    options=TRANCHES_EXPERIENCE,
    default=TRANCHES_EXPERIENCE
)

inclure_inconnus = st.sidebar.checkbox(
    "Inclure les expériences non renseignées",
    value=True
)

masque = population["Tranche_experience"].isin(tranches)

if inclure_inconnus:
    masque = (
        masque
        | population["Tranche_experience"].isna()
    )

population = population[masque].copy()
kpi = calculer_kpi(population)

comparaison = comparer_zones(df)

st.sidebar.metric(
    "Population sélectionnée",
    len(population)
)

st.sidebar.caption("Enquête Stack Overflow 2026")


# INDICATEURS
st.divider()

st.header(f"📊 Chiffres clés — {zone}")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Répondants professionnels",
    kpi["population"]
)

col2.metric(
    "Taux d'adoption",
    formater_taux(kpi["taux_adoption"])
)

col2.caption(
    f"N = {kpi['reponses_valides']} réponses valides"
)

col3.metric(
    "Utilisateurs de l'IA",
    kpi["utilisateurs"]
)

col3.caption(
    f"N = {kpi['reponses_valides']} réponses valides"
)

col4.metric(
    "Utilisation quotidienne",
    formater_taux(kpi["taux_quotidien"])
)

col4.caption(
    f"N = {kpi['frequences_valides']} utilisateurs "
    "avec fréquence renseignée"
)

st.caption(
    f"2026 — {zone} — Développeurs professionnels"
)


# SECTION 1 : ADOPTION
st.divider()

st.header("1. Adoption de l'intelligence artificielle")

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

    if not population.empty:

        st.plotly_chart(
            graphique_repartition(population),
            width="stretch"
        )

    st.caption(
        f"2026 — {zone} — Développeurs professionnels "
        f"— N = {len(population)}"
    )

st.info("""
Le taux d'adoption est calculé uniquement parmi les réponses
valides. Les réponses manquantes et contradictoires sont exclues
du calcul.
""")


# SECTION 2 : UTILISATION QUOTIDIENNE
st.divider()

st.header("2. Utilisation quotidienne de l'IA")

st.plotly_chart(
    graphique_quotidien(comparaison),
    width="stretch"
)

effectifs = " | ".join(
    f"{ligne.Zone} : N={ligne.Frequences_valides}"
    for ligne in comparaison.itertuples()
)

st.caption(
    "2026 — Développeurs professionnels utilisateurs "
    "de l'IA ayant renseigné leur fréquence — "
    + effectifs
)


# SECTION 3 : FREQUENCE PAR OUTIL
st.divider()

st.header("3. Fréquence d'utilisation par catégorie d'outil")

frequences = analyser_frequences(population)

if not frequences.empty:

    st.plotly_chart(
        graphique_frequences(frequences),
        width="stretch"
    )

    effectifs = (
        frequences[["Outil", "N_valides"]]
        .drop_duplicates()
    )

    details = " | ".join(
        f"{ligne.Outil} : N={ligne.N_valides}"
        for ligne in effectifs.itertuples()
    )

    st.caption(
        f"2026 — {zone} — Développeurs professionnels "
        "ayant renseigné la fréquence : " + details
    )

else:
    st.warning("Aucune fréquence disponible.")

st.caption(
    "Un même répondant peut utiliser plusieurs catégories d'outils."
)


# SECTION 4 : PERSPECTIVES
st.divider()

st.header("4. Perspectives d'évolution des usages")

perspectives = analyser_perspectives(population)

if not perspectives.empty:

    st.plotly_chart(
        graphique_perspectives(perspectives),
        width="stretch"
    )

    n_perspectives = (
        population["AIWorkExpectMore"].notna().sum()
    )

    st.caption(
        f"2026 — {zone} — Développeurs professionnels "
        f"— N = {n_perspectives} répondants renseignés "
        "— Réponses multiples"
    )

else:
    st.warning("Aucune réponse disponible.")

st.caption(
    "Les perspectives déclarées ne constituent pas "
    "une prévision certaine des usages futurs."
)
st.divider()

st.header("Adoption selon l'expérience professionnelle")

resultats_experience = analyser_experience(population)

if not resultats_experience.empty:

    st.plotly_chart(
        graphique_experience(resultats_experience),
        width="stretch"
    )

    details = " | ".join(
        f"{ligne.Experience} : N={ligne.Reponses_valides}"
        for ligne in resultats_experience.itertuples()
    )

    st.caption(
        f"2026 — {zone} — Développeurs professionnels "
        "avec expérience renseignée et réponse IA valide. "
        + details
    )

    st.dataframe(
        resultats_experience,
        hide_index=True,
        width="stretch"
    )

else:
    st.warning("Aucune donnée disponible.")

st.divider()

st.header("Temps consacré à l'IA au travail")

temps_ia = analyser_temps_ia(population)

if not temps_ia.empty:

    st.plotly_chart(
        graphique_temps_ia(temps_ia),
        width="stretch"
    )

    n_temps = population["AIDaily"].notna().sum()

    st.caption(
        f"2026 — {zone} — Développeurs professionnels "
        f"ayant répondu à AIDaily — N = {n_temps}"
    )

    st.dataframe(
        temps_ia,
        hide_index=True,
        width="stretch"
    )

else:
    st.warning("Aucune donnée disponible.")

st.caption(
    "Le temps déclaré ne constitue pas une mesure "
    "du gain de productivité."
)

# SECTION 5 : RECOMMANDATIONS
st.divider()

st.header("5. Recommandations pour notre ESN")

st.markdown("""
À partir des résultats observés, notre ESN pourrait :

- Identifier les freins à l'adoption de l'IA en France.
- Accompagner les développeurs dans la prise en main des outils.
- Mettre en place des formations adaptées aux usages professionnels.
- Expérimenter les assistants de code auprès d'équipes pilotes.
- Définir des bonnes pratiques d'utilisation et de vérification.
""")


# METHODOLOGIE
with st.expander("Méthodologie et limites"):

    st.markdown("""
    - Source : Stack Overflow Developer Survey 2026.
    - Population : répondants dont la création de code
      constitue une activité principale du travail.
    - Les répondants participent volontairement à l'enquête.
    - Les résultats ne représentent pas nécessairement
      tous les développeurs.
    - Les réponses manquantes ne sont pas considérées
      comme des non-utilisateurs.
    - Les réponses contradictoires sont exclues
      du taux d'adoption.
    - Les comparaisons géographiques présentent les trois zones,
      indépendamment du filtre sélectionné.
    - La France est incluse dans l'Europe et le monde.
    - La définition de l'Europe inclut notamment
      la Russie et la Turquie.
    - Les fréquences manquantes peuvent masquer certains
      usages quotidiens.
    """)

st.divider()

st.caption("AI Developer Insights 2026 | Axe 1 — Adoption de l'IA")