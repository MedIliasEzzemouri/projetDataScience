"""Page de l'axe 3 : productivité et bénéfices de l'IA."""

import pandas as pd
import streamlit as st

from src.data_loader import charger_donnees
from src.preprocessing import preparer_donnees
from src.filters import filtrer_zone
from src.analysis_productivite import (
    ORDRE_EXPERIENCE,
    ORDRE_PROFIL,
    ORDRE_TAILLE,
    ORDRE_USAGE,
    SEUIL_EFFECTIF_MIN,
    ajouter_dimensions_productivite,
    analyser_contribution_ia_jobease,
    analyser_jobease,
    analyser_satisfaction_taches,
    analyser_utilite_par_segment,
    analyser_utilite_taches,
    calculer_kpi_productivite,
    comparer_utilite_zones,
    croiser_utilite_satisfaction,
    filtrer_population_productivite,
    legende_population,
)
from src.visualizations_productivite import (
    graphique_jobease,
    graphique_jobease_ai,
    graphique_matrice_utilite_sat,
    graphique_satisfaction_taches,
    graphique_segments_heatmap,
    graphique_utilite_taches,
    graphique_utilite_zones,
)


st.set_page_config(
    page_title="Productivité et bénéfices",
    page_icon="⚡",
    layout="wide",
)

EFFECTIF_ALERTE = 100

SEGMENTS_EXPLORATION = {
    "Fréquence d'utilisation de l'IA": ("Frequence_usage", ORDRE_USAGE),
    "Expérience professionnelle": ("Tranche_experience", ORDRE_EXPERIENCE),
    "Taille de l'entreprise": ("Taille_entreprise", ORDRE_TAILLE),
    "Profil de poste": ("Profil_poste", ORDRE_PROFIL),
}


@st.cache_data
def obtenir_donnees() -> pd.DataFrame:
    return ajouter_dimensions_productivite(preparer_donnees(charger_donnees()))


def formater_pct(valeur: float) -> str:
    if pd.isna(valeur):
        return "N/D"
    return f"{valeur:.1f} %"


df = obtenir_donnees()


# Barre latérale : choix de zone synchronisé avec le socle commun
st.sidebar.title("Axe 3 — Productivité")

if "zone_productivite" not in st.session_state:
    st.session_state["zone_productivite"] = st.session_state.get("zone", "France")

zone = st.sidebar.selectbox(
    "Zone géographique",
    ["France", "Europe", "Monde"],
    key="zone_productivite",
)


# En-tête
st.title("⚡ Productivité et bénéfices de l'IA")
st.markdown("""
Où l'intelligence artificielle apporte-t-elle des **gains concrets** pour les développeurs,
et sur quelles tâches améliore-t-elle (ou dégrade-t-elle) leur **satisfaction au travail** ?
Cet axe aide notre ESN à cibler les cas d'usage à fort retour sur investissement.
""")


# Filtres exploratoires
with st.expander("Filtres d'exploration (appliqués aux comparaisons par zone)", expanded=False):
    c1, c2, c3, c4 = st.columns(4)
    filtre_usage = c1.multiselect(
        "Fréquence d'usage IA",
        ORDRE_USAGE,
        key="axe3_usage",
        placeholder="Toutes",
    )
    filtre_exp = c2.multiselect(
        "Expérience professionnelle",
        ORDRE_EXPERIENCE,
        key="axe3_exp",
        placeholder="Toutes",
    )
    filtre_taille = c3.multiselect(
        "Taille d'entreprise",
        ORDRE_TAILLE,
        key="axe3_taille",
        placeholder="Toutes",
    )
    filtre_profil = c4.multiselect(
        "Profil de poste",
        ORDRE_PROFIL,
        key="axe3_profil",
        placeholder="Tous",
    )

df_filtre = filtrer_population_productivite(
    df,
    experiences=filtre_exp,
    tailles=filtre_taille,
    profils=filtre_profil,
    usages=filtre_usage,
)
population = filtrer_zone(df_filtre, zone)

precisions = []
if filtre_usage:
    precisions.append(", ".join(filtre_usage))
if filtre_exp:
    precisions.append("exp. " + ", ".join(filtre_exp))
if filtre_taille:
    precisions.append(", ".join(filtre_taille))
if filtre_profil:
    precisions.append(", ".join(filtre_profil))
precision_texte = " | ".join(precisions)

if len(population) < SEUIL_EFFECTIF_MIN:
    st.warning(
        f"Seulement {len(population)} répondants pour cette sélection en {zone} "
        f"(seuil minimum : {SEUIL_EFFECTIF_MIN}). Élargissez les filtres ou changez de zone."
    )
    st.stop()


# Indicateurs clés
kpi = calculer_kpi_productivite(population)
st.header(f"Chiffres clés — {zone}")

k1, k2, k3, k4 = st.columns(4)
with k1:
    st.metric("Développeurs sélectionnés", kpi["population"])
    st.caption(f"Zone : {zone}")
with k2:
    st.metric("Utilité positive moyenne (7 tâches)", formater_pct(kpi["taux_utile_moyen"]))
    st.caption(f"Jusqu'à N = {kpi['n_utilite']} réponses applicables")

with k3:
    st.metric("Tâche la plus utile", formater_pct(kpi["top_util_taux"]))
    st.caption(f"{kpi['top_util_tache']} — N = {kpi['top_util_n']} réponses applicables")
with k4:
    st.metric("Satisfaction la + améliorée", formater_pct(kpi["top_sat_taux"]))
    st.caption(f"{kpi['top_sat_tache']} — N = {kpi['top_sat_n']} réponses valides")

st.caption(legende_population(len(population), zone, precision_texte))
st.divider()


# Préparation des tables
utilite = analyser_utilite_taches(population)
satisfaction = analyser_satisfaction_taches(population)
croisement = croiser_utilite_satisfaction(population)
comparaison_zones = comparer_utilite_zones(df_filtre)


# Vues interactives par onglets
tab_utilite, tab_sat, tab_profils, tab_jobease = st.tabs([
    "Utilité par tâche",
    "Satisfaction & bénéfices",
    "Profils & intensité d'usage",
    "Facteurs qui facilitent le travail",
])

with tab_utilite:
    col_g, col_d = st.columns(2)
    with col_g:
        st.plotly_chart(graphique_utilite_taches(utilite, zone), width="stretch")
        n_min_u = int(utilite["N"].min())
        n_max_u = int(utilite["N"].max())
        st.caption(
            legende_population(n_max_u, zone, precision_texte)
            + f" — N par tâche entre {n_min_u} et {n_max_u} (hors « Not applicable »)."
        )

    with col_d:
        st.plotly_chart(graphique_utilite_zones(comparaison_zones), width="stretch")
        effectifs_zones = " | ".join(
            f"{z} : max N={int(comparaison_zones.loc[comparaison_zones['Zone'] == z, 'N'].max())}"
            for z in ["France", "Europe", "Monde"]
        )
        st.caption(
            "2026 — Développeurs professionnels (hors « Not applicable ») — "
            + effectifs_zones
        )

    with st.expander("Voir le tableau détaillé et les intervalles de confiance à 95 %"):
        st.dataframe(
            utilite[["Tache", "N", "Taux_positif", "IC95_bas", "IC95_haut", "Très utile", "Utile", "Neutre / sans avis", "Peu ou pas utile"]],
            width="stretch",
            hide_index=True,
        )

with tab_sat:
    col_g, col_d = st.columns(2)
    with col_g:
        st.plotly_chart(graphique_satisfaction_taches(satisfaction, zone), width="stretch")
        n_min_s = int(satisfaction["N"].min())
        n_max_s = int(satisfaction["N"].max())
        st.caption(
            legende_population(n_max_s, zone, precision_texte)
            + f" — N par tâche entre {n_min_s} et {n_max_s}."
        )

    with col_d:
        st.plotly_chart(graphique_matrice_utilite_sat(croisement, zone), width="stretch")
        st.caption(
            "Lecture ESN : en haut à droite, les tâches à la fois très utiles et satisfaisantes. "
            "Les bulles plus grandes/rouges signalent une part plus élevée de baisse de satisfaction."
        )

    with st.expander("Voir le croisement complet Utilité × Satisfaction"):
        st.dataframe(croisement, width="stretch", hide_index=True)

with tab_profils:
    critere = st.selectbox(
        "Segmenter l'utilité de l'IA par :",
        list(SEGMENTS_EXPLORATION.keys()),
        key="axe3_segment",
    )
    col_seg, ordre_seg = SEGMENTS_EXPLORATION[critere]
    table_seg, sizes_seg = analyser_utilite_par_segment(population, col_seg, ordre=ordre_seg)

    if table_seg.empty:
        st.info("Pas assez de données renseignées pour ce critère dans la population sélectionnée.")
    else:
        st.plotly_chart(
            graphique_segments_heatmap(
                table_seg,
                sizes_seg,
                f"Part jugeant l'IA utile ou très utile selon : {critere.lower()} — {zone}",
            ),
            width="stretch",
        )
        n_total_seg = int(sizes_seg.sum())
        st.caption(
            legende_population(n_total_seg, zone, f"{critere.lower()}")
            + f" — Les groupes de moins de {SEUIL_EFFECTIF_MIN} répondants sont masqués."
        )
        if n_total_seg < EFFECTIF_ALERTE:
            st.warning(f"Effectif modéré (N = {n_total_seg}) : interpréter avec prudence ou passer en Europe/Monde.")

with tab_jobease:
    jobease_df, n_je = analyser_jobease(population)
    jobease_ai_df, n_je_ai = analyser_contribution_ia_jobease(population)

    col_g, col_d = st.columns(2)
    with col_g:
        if jobease_df.empty:
            st.info("Aucune réponse disponible pour cette sélection.")
        else:
            st.plotly_chart(graphique_jobease(jobease_df, zone), width="stretch")
            st.caption(legende_population(n_je, zone, "facteur principal sur 6 mois"))
    with col_d:
        if jobease_ai_df.empty:
            st.info("Aucune réponse disponible sur la contribution de l'IA.")
        else:
            st.plotly_chart(graphique_jobease_ai(jobease_ai_df, zone), width="stretch")
            st.caption(legende_population(n_je_ai, zone, "réponses à la contribution de l'IA"))


# Enseignements pour le commanditaire
st.divider()
st.header("Enseignements pour notre ESN")

points = []
if not utilite.dropna(subset=["Taux_positif"]).empty:
    top_u = utilite.sort_values("Taux_positif", ascending=False).iloc[0]
    bot_u = utilite.sort_values("Taux_positif", ascending=True).iloc[0]
    points.append(
        f"**Gains les plus nets en {zone}** : l'IA est jugée utile ou très utile d'abord sur "
        f"**{top_u['Tache']}** ({top_u['Taux_positif']:.1f} %, N={int(top_u['N'])}), "
        f"loin devant **{bot_u['Tache']}** ({bot_u['Taux_positif']:.1f} %, N={int(bot_u['N'])})."
    )

if not satisfaction.dropna(subset=["Taux_diminue"]).empty:
    top_sat = satisfaction.sort_values("Taux_ameliore", ascending=False).iloc[0]
    top_friction = satisfaction.sort_values("Taux_diminue", ascending=False).iloc[0]
    points.append(
        f"**Satisfaction vs frictions** : **{top_sat['Tache']}** obtient la plus forte amélioration "
        f"de satisfaction ({top_sat['Taux_ameliore']:.1f} %, N={int(top_sat['N'])}), tandis que "
        f"**{top_friction['Tache']}** concentre le plus de baisses de satisfaction "
        f"({top_friction['Taux_diminue']:.1f} %)."
    )

if not jobease_ai_df.empty:
    part_ia = float(
        jobease_ai_df.loc[
            jobease_ai_df["Reponse"].isin(["Raison principale (IA)", "L'IA a contribué"]),
            "Part",
        ].sum()
    )
    points.append(
        f"**Impact global sur le quotidien** : parmi les réponses sur les facteurs ayant facilité "
        f"le travail (N={n_je_ai}), **{part_ia:.1f} %** attribuent tout ou partie du gain à l'IA."
    )

st.markdown("\n".join(f"- {p}" for p in points))


# Limites méthodologiques
with st.expander("Méthodologie et limites de l'étude"):
    st.markdown("""
    - L'enquête repose sur des **répondants volontaires** à un questionnaire en ligne :
      les résultats décrivent les répondants et ne représentent pas l'ensemble des développeurs.
    - Chaque indicateur affiche la zone, l'année (**2026**) et le nombre exact de répondants (**N**).
    - Pour l'utilité (`AIImpact_1..7`), les sans-réponse et les réponses « *Not applicable* »
      sont exclus du dénominateur afin de mesurer l'utilité parmi les développeurs concernés.
    - Les segments comptant moins de **30 répondants** sont masqués pour éviter des pourcentages trompeurs.
    - La France est incluse dans l'Europe et dans le monde.
    - Les écarts observés traduisent des associations déclaratives, pas des liens de causalité.
    """)

st.divider()
st.caption("Source : Stack Overflow Developer Survey 2026")