import pandas as pd
import streamlit as st

from src.data_loader import charger_donnees
from src.preprocessing import preparer_donnees
from src.filters import filtrer_zone, ajouter_experience, TRANCHES_EXPERIENCE

from src.analysis import (
    calculer_kpi,
    comparer_zones,
    analyser_frequences,
    analyser_perspectives,
    compter_repondants_perspectives,
    analyser_experience,
    analyser_temps_ia
)

from src.visualizations import (
    graphique_adoption,
    graphique_repartition,
    graphique_quotidien,
    graphique_frequences,
    graphique_perspectives,
    graphique_experience,
    graphique_temps_ia,
    TEMPS_FR,
    TACHES_FR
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

    return f"{valeur:.2f} %".replace(".", ",")


SEUIL_PRUDENCE = 30


def avertir_effectif(n):
    if 0 < n < SEUIL_PRUDENCE:
        st.warning(f"Effectif faible (N = {n}) : interpréter avec prudence.")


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

tranches = st.sidebar.multiselect(
    "Expérience professionnelle",
    options=TRANCHES_EXPERIENCE,
    default=TRANCHES_EXPERIENCE
)

inclure_inconnus = st.sidebar.checkbox(
    "Inclure les expériences non renseignées",
    value=True
)

masque = df["Tranche_experience"].isin(tranches)

if inclure_inconnus:
    masque = (
        masque
        | df["Tranche_experience"].isna()
    )

base_experience = df[masque].copy()
population = filtrer_zone(base_experience, zone)
kpi = calculer_kpi(population)

comparaison = comparer_zones(base_experience)

st.sidebar.metric(
    "Population sélectionnée",
    len(population)
)

st.sidebar.caption("Enquête Stack Overflow 2026")
selection = ", ".join(tranches) or "Aucune tranche"
if inclure_inconnus:
    selection += " + expérience non renseignée"
st.caption(f"Expérience sélectionnée : {selection}")
st.caption("Les comparaisons géographiques conservent les trois zones et appliquent le même filtre d’expérience.")
if population.empty:
    st.warning("Aucun répondant dans cette sélection. Modifiez les filtres pour poursuivre.")
    st.stop()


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

avertir_effectif(kpi["reponses_valides"])
if pd.notna(kpi["taux_adoption"]):
    st.markdown(f"**À retenir :** {formater_taux(kpi['taux_adoption'])} des répondants ayant fourni une réponse valide dans la sélection utilisent l’IA (N = {kpi['reponses_valides']}).")
else:
    st.warning("Aucune réponse valide sur l’adoption dans cette sélection.")
monde = comparaison.loc[comparaison["Zone"].eq("Monde")].iloc[0]
if zone != "Monde" and pd.notna(kpi["taux_adoption"]) and pd.notna(monde.Taux_adoption):
    ecart = kpi["taux_adoption"] - monde.Taux_adoption
    st.caption(f"Écart descriptif avec le monde : {ecart:+.2f} points de pourcentage. Les populations se recouvrent.")
if comparaison["Reponses_valides"].between(1, SEUIL_PRUDENCE - 1).any():
    st.warning("Au moins une zone présente moins de 30 réponses valides.")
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


avertir_effectif(kpi["frequences_valides"])
if pd.notna(kpi["taux_quotidien"]):
    st.markdown(f"**À retenir :** {formater_taux(kpi['taux_quotidien'])} des utilisateurs de la sélection ayant renseigné une fréquence utilisent au moins une catégorie d’outil quotidiennement.")
else:
    st.warning("Aucune fréquence valide parmi les utilisateurs sélectionnés.")
if comparaison["Frequences_valides"].between(1, SEUIL_PRUDENCE - 1).any():
    st.warning("Au moins une zone présente moins de 30 utilisateurs avec fréquence renseignée.")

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

    if effectifs["N_valides"].lt(SEUIL_PRUDENCE).any():
        st.warning("Au moins une catégorie a moins de 30 réponses.")
    quotidien = frequences.loc[frequences["Frequence"].eq("Daily")].sort_values("Nombre", ascending=False)
    if not quotidien.empty:
        premier = quotidien.iloc[0]
        st.markdown(f"**À retenir :** {premier.Outil} arrive en tête des citations quotidiennes ({premier.Nombre} sur {premier.N_valides} réponses à cette catégorie). Les bases diffèrent selon les outils.")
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

    n_perspectives = compter_repondants_perspectives(population)

    st.caption(
        f"2026 — {zone} — Développeurs professionnels "
        f"— N = {n_perspectives} répondants renseignés "
        "— Réponses multiples"
    )

    avertir_effectif(n_perspectives)
    premier = perspectives.iloc[0]
    tache = TACHES_FR.get(premier.Tache, premier.Tache)
    st.markdown(f"**À retenir :** « {tache} » figure en tête des tâches citées ({premier.Nombre} répondants sur {n_perspectives}).")
else:
    st.warning("Aucune réponse disponible.")

st.caption(
    "Les perspectives déclarées ne constituent pas "
    "une prévision certaine des usages futurs."
)
st.divider()

st.header("5. Adoption selon l'expérience professionnelle")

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
        column_config={
            "Experience": "Expérience", "Population": "Population",
            "Reponses_valides": "N adoption", "Frequences_valides": "N fréquence",
            "Taux_adoption": st.column_config.NumberColumn("Adoption (%)", format="%.2f"),
            "Taux_quotidien": st.column_config.NumberColumn("Usage quotidien (%)", format="%.2f"),
        },
        hide_index=True,
        width="stretch"
    )

    if resultats_experience["Reponses_valides"].between(1, SEUIL_PRUDENCE - 1).any() or resultats_experience["Frequences_valides"].between(1, SEUIL_PRUDENCE - 1).any():
        st.warning("Au moins un groupe présente un effectif inférieur à 30.")
    groupes = resultats_experience.loc[resultats_experience["Reponses_valides"].ge(SEUIL_PRUDENCE)].dropna(subset=["Taux_adoption"])
    if len(groupes) >= 2:
        haut = groupes.loc[groupes["Taux_adoption"].idxmax()]
        bas = groupes.loc[groupes["Taux_adoption"].idxmin()]
        st.markdown(f"**À retenir :** parmi les groupes avec au moins 30 réponses valides, l’adoption varie de {formater_taux(bas.Taux_adoption)} ({bas.Experience}) à {formater_taux(haut.Taux_adoption)} ({haut.Experience}). Ce constat ne prouve pas un effet causal de l’expérience.")
else:
    st.warning("Aucune donnée disponible.")

st.divider()

st.header("6. Temps consacré à l'IA au travail")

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
        temps_ia.assign(Temps=temps_ia["Temps"].replace(TEMPS_FR)),
        column_config={"Temps": "Temps déclaré", "Nombre": "Répondants", "Pourcentage": st.column_config.NumberColumn("Part (%)", format="%.2f")},
        hide_index=True,
        width="stretch"
    )

    avertir_effectif(n_temps)
    premier = temps_ia.iloc[0]
    st.markdown(f"**À retenir :** la modalité la plus citée est « {TEMPS_FR.get(premier.Temps, premier.Temps)} » ({formater_taux(premier.Pourcentage)}, N = {n_temps}).")
else:
    st.warning("Aucune donnée disponible.")

st.caption(
    "Le temps déclaré ne constitue pas une mesure "
    "du gain de productivité."
)

# SECTION 5 : RECOMMANDATIONS
st.divider()

st.header("7. Recommandations pour notre ESN")

st.markdown("""
À partir des résultats observés, notre ESN pourrait :

- Diagnostiquer les usages et les freins dans les équipes françaises avant de généraliser les outils.
- Accompagner les développeurs dans la prise en main des outils.
- Adapter les formations aux écarts observés par expérience, sans supposer que l’ancienneté explique à elle seule ces écarts.
- Expérimenter les outils auprès d’équipes pilotes, puis mesurer la qualité du code, le temps de réalisation et les incidents.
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
      indépendamment de la zone sélectionnée, mais avec le même filtre d’expérience.
    - Le seuil de 30 réponses est un repère descriptif de prudence, pas un test de significativité.
    - Les effectifs varient selon la question ; les expériences non renseignées sont exclues du graphique par expérience.
    - La France est incluse dans l'Europe et le monde.
    - La définition de l'Europe inclut notamment
      la Russie et la Turquie.
    - Les fréquences manquantes peuvent masquer certains
      usages quotidiens.
    """)

st.divider()

st.caption("AI Developer Insights 2026 | Axe 1 — Adoption de l'IA")
