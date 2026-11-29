"""Page de l'axe 5. Affichage seulement : les calculs sont dans src/axe5_analysis.py."""

import pandas as pd
import streamlit as st

from src.axe5_analysis import (
    AVOID_LABELS,
    DIMENSIONS,
    INDICATORS,
    JUNIOR,
    LEARN_AI_LABELS,
    LEARN_HOW_LABELS,
    NEGATIVE_INDICATORS,
    SENIOR,
    SENIORITY_ORDER,
    add_axe5_columns,
    distribution_by_group,
    gaps_vs_overall,
    indicator_by_group,
    junior_senior_gap,
    overall_rates,
    profile_matrix,
    shares_by_group,
)
from src.interface_axes import load_survey, population_caption, setup_page, volunteer_notice
from src.preparation_axes import MIN_GROUP_SIZE, filter_profiles, role_family_options, select_population
from src.graphiques_axes import (
    COLORS,
    bar_chart,
    gap_heatmap,
    heatmap,
    kpi_card,
    rate_bars,
    section_header,
    stacked_bar,
)

PURPLE = COLORS["secondary"]
AT_WORK = "Se forme à l'IA au travail"
LACK_TRAINING = "Évite l'IA faute de formation"
SENIORITY_COLORS = dict(zip(SENIORITY_ORDER, ["#ddd6fe", "#a78bfa", "#7c3aed", "#4c1d95"]))

zone = setup_page("Compétences")
section_header("05", "Profils, compétences et formation", PURPLE)
st.markdown("**Question pour l'ESN** : quels profils accompagner en priorité, et comment ?")

with st.expander(":material/tune: Filtres de l'axe 5", expanded=False):
    families = st.multiselect("Familles de métiers", role_family_options(), key="axe5_roles", placeholder="Toutes")

pop = filter_profiles(add_axe5_columns(select_population(load_survey(), zone)), families)
who = "développeurs professionnels" + (f" ({', '.join(families)})" if families else "")

if len(pop) < MIN_GROUP_SIZE:
    st.warning(f"Seulement {len(pop)} répondants en {zone} : en dessous de {MIN_GROUP_SIZE}, "
               "les pourcentages ne sont pas fiables. Élargissez la sélection.")
    st.stop()

overall = overall_rates(pop)
gaps_js = {label: junior_senior_gap(pop, label) for label in INDICATORS}


def versus(label: str) -> str:
    """« 46 % vs 67 % » pour juniors / seniors, ou « — » si un groupe est trop petit."""
    g = gaps_js[label]
    return f"{g['junior']:.0%} vs {g['senior']:.0%}" if g else "—"


k1, k2, k3, k4 = st.columns(4)
with k1:
    kpi_card("Se forment à l'IA au travail", f"{overall.loc[AT_WORK, 'taux']:.0%}",
             f"des {int(overall.loc[AT_WORK, 'n'])} répondants", PURPLE)
with k2:
    kpi_card("Usage quotidien : juniors vs seniors", versus("Usage quotidien de l'IA"),
             "0–5 ans vs 20 ans et +", PURPLE)
with k3:
    kpi_card("Peur pour ses compétences : juniors vs seniors",
             versus("Évite l'IA par peur de perdre ses compétences"), "raison principale d'éviter l'IA", PURPLE)
with k4:
    kpi_card("Évitent l'IA faute de formation", f"{overall.loc[LACK_TRAINING, 'taux']:.0%}",
             f"des {int(overall.loc[LACK_TRAINING, 'n'])} répondants", COLORS["text"])
population_caption(len(pop), zone, who)

dimension = st.segmented_control("Comparer selon", list(DIMENSIONS), default="Expérience professionnelle",
                                 key="axe5_dimension", required=True)
group_col = DIMENSIONS[dimension][0]

tab_adopt, tab_js, tab_train, tab_brakes, tab_support = st.tabs([
    ":material/trending_up: Adoption par profil", ":material/compare_arrows: Juniors / seniors",
    ":material/school: Formation", ":material/block: Freins", ":material/support: Profils à accompagner",
])

with tab_adopt:
    indicator = st.selectbox("Indicateur", list(INDICATORS), key="axe5_indicator")
    table = indicator_by_group(pop, indicator, dimension)
    st.plotly_chart(rate_bars(table, overall.loc[indicator, "taux"], f"{indicator} — par {dimension.lower()}",
                              PURPLE, MIN_GROUP_SIZE), width="stretch")
    population_caption(int(table["n"].sum()), zone, f"{who} · dénominateur : {INDICATORS[indicator][1]}")
    st.caption("Traits fins : intervalle de confiance à 95 %. Ligne pointillée : moyenne de la zone.")

with tab_js:
    matrix, sizes = profile_matrix(pop, "Expérience professionnelle")
    st.plotly_chart(bar_chart(matrix.T, "Indicateurs selon l'expérience", colors=SENIORITY_COLORS),
                    width="stretch")
    population_caption(int(sizes.sum()), zone, f"{who} · n par groupe : "
                       + ", ".join(f"{g} {n}" for g, n in sizes.items()))
    rows = {label: g for label, g in gaps_js.items() if g}
    if rows:
        detail = pd.DataFrame({
            label: {"Juniors": f"{g['junior']:.0%} [{g['junior_ic'][0]:.0%} ; {g['junior_ic'][1]:.0%}]",
                    "Seniors": f"{g['senior']:.0%} [{g['senior_ic'][0]:.0%} ; {g['senior_ic'][1]:.0%}]",
                    "Écart": f"{g['ecart_points']:+.0f} pts",
                    "Lecture": "écart net" if not g["chevauchement"] else "prudence"}
            for label, g in rows.items()}).T
        st.dataframe(detail, width="stretch")
        st.caption("« Écart net » : intervalles de confiance à 95 % disjoints. « Prudence » : ils se chevauchent.")
    else:
        st.info(f"Juniors ou seniors sous {MIN_GROUP_SIZE} répondants pour cette sélection.")

with tab_train:
    learn, n_learn = distribution_by_group(pop, "LearnAI", group_col, list(LEARN_AI_LABELS), LEARN_AI_LABELS)
    st.plotly_chart(stacked_bar(learn, n_learn, f"Apprentissage de l'IA dans l'année — par {dimension.lower()}",
                                MIN_GROUP_SIZE), width="stretch")
    population_caption(int(n_learn.sum()), zone, f"{who}, ayant répondu à la question")
    methods = list(LEARN_HOW_LABELS)[:7]
    how, n_how = shares_by_group(pop, "LearnAIHow", group_col, methods)
    how = how.rename(columns=LEARN_HOW_LABELS)
    st.plotly_chart(heatmap(how, n_how, "Comment ils apprennent l'IA (plusieurs réponses possibles)",
                            MIN_GROUP_SIZE, PURPLE), width="stretch")
    population_caption(int(n_how.sum()), zone, f"{who} qui se forment à l'IA, ayant répondu à la question")

with tab_brakes:
    avoid, n_avoid = distribution_by_group(pop, "AIAvoid", group_col, list(AVOID_LABELS), AVOID_LABELS)
    st.plotly_chart(stacked_bar(avoid, n_avoid, f"Raison principale d'éviter l'IA — par {dimension.lower()}",
                                MIN_GROUP_SIZE), width="stretch")
    population_caption(int(n_avoid.sum()), zone, f"{who}, ayant répondu à la question")
    st.info(f"« Difficulté / manque de formation » est cité par "
            f"{overall.loc[LACK_TRAINING, 'taux']:.0%} des répondants seulement. "
            "Une adoption plus faible ne se lit donc pas comme un manque de formation déclaré.")

with tab_support:
    matrix, sizes = profile_matrix(pop, dimension)
    gaps = gaps_vs_overall(matrix, overall)
    st.plotly_chart(gap_heatmap(gaps, sizes, NEGATIVE_INDICATORS,
                                f"Écart à la moyenne ({zone}), en points — par {dimension.lower()}",
                                MIN_GROUP_SIZE), width="stretch")
    population_caption(int(sizes.sum()), zone, who)
    st.caption("Violet : plus favorable que la moyenne. Orange : moins favorable. "
               "Chaque indicateur garde son propre dénominateur.")

st.divider()
st.markdown("#### :material/lightbulb: À retenir pour l'ESN")
points = []
for label, text in [("Usage quotidien de l'IA", "utilisent l'IA chaque jour"),
                    ("Se forme à l'IA au travail", "se forment à l'IA au travail"),
                    ("Évite l'IA par peur de perdre ses compétences", "évitent l'IA par peur pour leurs compétences")]:
    g = gaps_js[label]
    if g:
        reading = "écart net" if not g["chevauchement"] else "écart à confirmer"
        points.append(f"Juniors : **{g['junior']:.0%}** {text}, contre **{g['senior']:.0%}** des seniors ({reading}).")
points.append(f"Seuls **{overall.loc[LACK_TRAINING, 'taux']:.0%}** évitent l'IA faute de formation : "
              "le frein principal n'est pas le manque de formation déclaré.")
st.markdown("\n".join(f"- {p}" for p in points))
st.caption("Associations observées, pas des causes. Juniors = 0–5 ans d'expérience ; seniors = 20 ans et plus.")
volunteer_notice()
