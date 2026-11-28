import pandas as pd
import streamlit as st

from src.data_loader import charger_donnees
from src.preprocessing import preparer_donnees
from src.filters import filtrer_zone
from src.analysis_confiance import (
    ORDRE_SOURCES,
    ajouter_anciennete,
    calculer_evitement,
    comparer_zones_confiance,
    croiser,
    legende_population,
    repartition,
    repartition_motifs
)
from src.visualizations_confiance import (
    graphique_repartition_confiance,
    graphique_segments_confiance,
    graphique_zones_confiance
)


st.set_page_config(
    page_title="Confiance dans l'IA",
    page_icon="🤖",
    layout="wide"
)


QUESTIONS = {
    "AITrust": (
        "How much do you trust the output from AI tools "
        "or AI agents as part of your workflow?"
    ),
    "AIAvoid": (
        "Do you try to avoid using AI tools or agents at work "
        "or school?"
    ),
    "KnowledgeSourceAI": (
        "How important is source attribution when deciding whether "
        "to trust an AI-generated technical answer?"
    ),
    "KnowAgentTrust": (
        "When using AI tools or agents for work, how much control "
        "do you usually have over the work information they use?"
    ),
    "AIRetain": (
        "When AI tools remember things about your work, who should "
        "control that memory?"
    )
}

SEGMENTS = {
    "Ancienneté de pratique du code": "Anciennete",
    "Taille de l'entreprise": "OrgSize",
    "Usage quotidien de l'IA": "Usage"
}

EFFECTIF_ALERTE = 100


@st.cache_data
def obtenir_donnees():
    df = ajouter_anciennete(preparer_donnees(charger_donnees()))

    df["Usage"] = (
        df["Usage_quotidien_IA"]
        .map({True: "Usage quotidien", False: "Usage non quotidien"})
        .where(df["Frequence_renseignee"])
    )

    return df


def part_modalite(table, modalite):
    ligne = table.loc[table["Modalite"] == modalite, "Part"]

    if ligne.empty:
        return float("nan")

    return float(ligne.iloc[0])


def formater_part(valeur):
    if pd.isna(valeur):
        return "N/D"

    return f"{valeur:.1f} %"


def afficher_legende(total, zone, cle):
    st.caption(legende_population(total, zone, QUESTIONS[cle]))

    if total < EFFECTIF_ALERTE:
        st.warning(
            f"Effectif faible (n = {total}) : "
            "interpréter avec prudence."
        )


df = obtenir_donnees()


st.sidebar.title("Axe 4 — Confiance")

if "zone_confiance" not in st.session_state:
    st.session_state["zone_confiance"] = st.session_state.get(
        "zone", "France"
    )

zone = st.sidebar.selectbox(
    "Zone géographique",
    ["France", "Europe", "Monde"],
    key="zone_confiance"
)

population = filtrer_zone(df, zone)


st.title("Confiance, risques et freins")

st.markdown("""
Les développeurs répondants font-ils confiance aux sorties de l'IA,
et qu'est-ce qui freine son usage ? Cet axe éclaire ce que
l'ESN doit mettre en place pour un déploiement maîtrisé.
""")

if population.empty:
    st.info("Aucun répondant dans cette population.")
    st.stop()


table_confiance, n_confiance = repartition(population, "AITrust")
evitement = calculer_evitement(population)

st.header(f"Chiffres clés — {zone}")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Répondants professionnels", len(population))

with col2:
    st.metric(
        "Confiance si vérifiable",
        formater_part(part_modalite(
            table_confiance,
            "Confiance si je peux vérifier facilement"
        ))
    )
    st.caption(f"N = {n_confiance} réponses valides")

with col3:
    st.metric(
        "Pas de confiance pour la plupart des tâches",
        formater_part(part_modalite(
            table_confiance,
            "Pas de confiance pour la plupart des tâches"
        ))
    )
    st.caption(f"N = {n_confiance} réponses valides")

with col4:
    st.metric("Citent un motif d'évitement", formater_part(evitement["part"]))
    st.caption(f"N = {evitement['repondants']} réponses valides")

st.caption(
    f"Population : développeurs professionnels — {zone} — Enquête 2026."
)

st.divider()


st.header("Niveau de confiance dans les sorties de l'IA")

col1, col2 = st.columns(2)

with col1:
    st.plotly_chart(
        graphique_repartition_confiance(
            table_confiance,
            f"Confiance dans les sorties de l'IA — {zone}"
        ),
        width="stretch"
    )
    afficher_legende(n_confiance, zone, "AITrust")

with col2:
    comparaison = comparer_zones_confiance(df, "AITrust")

    st.plotly_chart(
        graphique_zones_confiance(
            comparaison,
            "Confiance selon la zone géographique"
        ),
        width="stretch"
    )

    effectifs = " | ".join(
        f"{ligne.Zone} : N={ligne.N_valides}"
        for ligne in comparaison.drop_duplicates("Zone").itertuples()
    )

    st.caption(
        "2026 — Développeurs professionnels — "
        "Réponses valides : " + effectifs
    )

st.divider()


st.header("Confiance selon le profil")

choix = st.selectbox(
    "Segmenter par",
    list(SEGMENTS.keys()),
    key="segment_confiance"
)

table_segments, effectifs_segments, n_segments = croiser(
    population, "AITrust", SEGMENTS[choix]
)

if table_segments.empty:
    st.info("Pas assez de répondants pour ce croisement.")
else:
    st.plotly_chart(
        graphique_segments_confiance(
            table_segments,
            f"Confiance selon : {choix.lower()} — {zone}"
        ),
        width="stretch"
    )

    detail = " | ".join(
        f"{segment} : N={nombre}"
        for segment, nombre in effectifs_segments.items()
    )

    afficher_legende(n_segments, zone, "AITrust")
    st.caption(
        "Effectifs par segment : " + detail
        + ". Les segments de moins de 30 répondants sont masqués."
    )

st.divider()


st.header("Source des réponses générées")

table_sources, n_sources = repartition(
    population, "KnowledgeSourceAI", ordre=ORDRE_SOURCES
)

st.plotly_chart(
    graphique_repartition_confiance(
        table_sources,
        f"Importance de l'attribution des sources — {zone}",
        trier=False
    ),
    width="stretch"
)

afficher_legende(n_sources, zone, "KnowledgeSourceAI")

st.divider()


st.header("Freins à l'usage de l'IA")

table_motifs, n_motifs = repartition_motifs(population)

col1, col2 = st.columns([1, 2])

with col1:
    st.metric("Citent un motif d'évitement", formater_part(evitement["part"]))
    st.caption(
        f"{evitement['evitent']} répondants sur "
        f"{evitement['repondants']} réponses valides."
    )

with col2:
    if table_motifs.empty:
        st.info("Aucun répondant n'évite l'IA dans cette population.")
    else:
        st.plotly_chart(
            graphique_repartition_confiance(
                table_motifs,
                f"Motifs d'évitement de l'IA — {zone}"
            ),
            width="stretch"
        )
        st.caption(
            f"Parmi les répondants qui citent un motif d'évitement : "
            f"N = {n_motifs}. "
            + legende_population(
                n_motifs, zone, QUESTIONS["AIAvoid"]
            )
        )

st.divider()


st.header("Contrôle des données et de la mémoire")

col1, col2 = st.columns(2)

with col1:
    table_controle, n_controle = repartition(population, "KnowAgentTrust")

    st.plotly_chart(
        graphique_repartition_confiance(
            table_controle,
            f"Contrôle des informations fournies à l'IA — {zone}"
        ),
        width="stretch"
    )
    afficher_legende(n_controle, zone, "KnowAgentTrust")

with col2:
    table_memoire, n_memoire = repartition(population, "AIRetain")

    st.plotly_chart(
        graphique_repartition_confiance(
            table_memoire,
            f"Qui doit contrôler la mémoire de l'IA — {zone}"
        ),
        width="stretch"
    )
    afficher_legende(n_memoire, zone, "AIRetain")

st.divider()


st.header("Enseignements pour notre ESN")

verif = part_modalite(
    table_confiance, "Confiance si je peux vérifier facilement"
)
decisions = part_modalite(
    table_confiance, "Confiance y compris pour les décisions importantes"
)

texte = (
    f"Zone {zone} : {verif:.1f} % des répondants à la question sur la "
    f"confiance (n = {n_confiance}) disent faire confiance à l'IA quand "
    f"ils peuvent vérifier facilement la sortie, et seulement "
    f"{decisions:.1f} % l'étendent aux décisions importantes."
)

if not table_motifs.empty:
    premier = table_motifs.iloc[0]
    texte += (
        f" Parmi ceux qui citent un motif d'évitement (n = {n_motifs}), "
        f"le plus fréquent est : {premier['Modalite'].lower()} "
        f"({premier['Part']:.1f} %)."
    )

st.markdown(texte)


with st.expander("Méthodologie et limites de l'étude"):

    st.markdown("""
    - L'enquête repose sur des répondants volontaires.
    - Les résultats ne sont pas représentatifs de tous les développeurs.
    - Chaque question a son propre nombre de répondants,
      affiché sous chaque figure.
    - Les parts sont calculées sur les réponses valides à la question ;
      les non-réponses sont exclues.
    - « Not sure / I do not use AI tools » est exclu de la confiance,
      et « I do not use AI tools or agents for work » du contrôle.
    - Les motifs d'évitement sont calculés parmi les répondants
      qui évitent l'IA seulement.
    - Les segments de moins de 30 répondants sont masqués.
    - La France est incluse dans l'Europe et dans le monde.
    - Les différences faibles entre zones, surtout avec la France,
      ne sont pas nécessairement significatives.
    - Citer un motif d'évitement ne signifie pas ne pas utiliser l'IA.
    """)

st.divider()

st.caption("Source : Stack Overflow Developer Survey 2026")