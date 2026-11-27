"""Page de l'axe 2. Affichage seulement : les calculs sont dans src/axe2_analysis.py."""

import pandas as pd
import streamlit as st

from src.axe2_analysis import (
    DAILY_LABELS,
    SWITCH_LABELS,
    TASK_LABELS,
    TASK_QUESTIONS,
    TOOL_CATALOGS,
    add_role_family,
    ai_users,
    compare_zones,
    filter_profiles,
    multiselect_shares,
    role_family_options,
    shares_by_group,
    single_choice_shares,
    tool_retention,
)
from src.graphiques_axes import COLORS, bar_chart, heatmap, kpi_card, section_header
from src.interface_axes import load_survey, population_caption, setup_page, volunteer_notice
from src.preparation_axes import EXPERIENCE_LABELS, MIN_GROUP_SIZE, ZONES, select_population

WHO = "développeurs professionnels utilisateurs d'IA"

zone = setup_page("Outils IA")
section_header("02", "Outils et usages de l'IA")
st.markdown(
    "**Question pour l'ESN** : quels outils d'IA et quels cas d'usage prioriser "
    "pour équiper ses développeurs ?"
)

survey = load_survey()

with st.expander(":material/tune: Filtres de l'axe 2 — affiner les profils", expanded=False):
    c1, c2 = st.columns(2)
    families = c1.multiselect("Familles de métiers", role_family_options(), key="axe2_roles", placeholder="Toutes")
    exp_groups = c2.multiselect(
        "Expérience professionnelle (années)", EXPERIENCE_LABELS, key="axe2_exp", placeholder="Toutes"
    )
    st.caption("Les filtres s'appliquent aux trois zones, pour que les comparaisons restent cohérentes.")

pops = {z: filter_profiles(add_role_family(select_population(survey, z)), families, exp_groups) for z in ZONES}
users = {z: ai_users(p) for z, p in pops.items()}
current = users[zone]

who = WHO
if families or exp_groups:
    details = ", ".join(families) if families else ""
    if exp_groups:
        details += (" · " if details else "") + "expérience " + ", ".join(exp_groups) + " ans"
    who = f"{WHO} ({details})"

if len(current) < MIN_GROUP_SIZE:
    st.warning(
        f"Seulement {len(current)} répondants pour cette sélection en {zone} : "
        f"en dessous de {MIN_GROUP_SIZE}, les pourcentages ne sont pas fiables. "
        "Élargissez les filtres ou choisissez une autre zone."
    )
    st.stop()

code_col = TOOL_CATALOGS["Assistants et agents de code"]["used"]
want_col = TOOL_CATALOGS["Assistants et agents de code"]["want"]
tools_zone, n_tools_zone = multiselect_shares(current, code_col)
retention_zone = tool_retention(current, code_col, want_col)
daily_code, n_daily = single_choice_shares(current, "AIFreq_1")

top_tool = tools_zone.index[0] if n_tools_zone else "—"
k1, k2, k3, k4 = st.columns(4)
with k1:
    kpi_card("Outil de code principal", top_tool,
             f"{tools_zone['part'].iloc[0]:.0%} des {n_tools_zone} répondants" if n_tools_zone else "")
with k2:
    if top_tool in retention_zone.index:
        kpi_card("Veulent continuer avec", f"{retention_zone.loc[top_tool, 'veulent_continuer']:.0%}",
                 f"des {retention_zone.loc[top_tool, 'utilisateurs']} utilisateurs de {top_tool}", COLORS["secondary"])
    else:
        kpi_card("Veulent continuer avec", "—", f"moins de {MIN_GROUP_SIZE} utilisateurs", COLORS["secondary"])
with k3:
    daily = daily_code["part"].get("Daily", float("nan"))
    kpi_card("Assistant de code au quotidien", f"{daily:.0%}", f"des {n_daily} utilisateurs d'assistants de code")
with k4:
    kpi_card("Répondants", f"{len(current):,}".replace(",", " "),
             f"utilisateurs d'IA · {zone} · 2026", COLORS["text"])
population_caption(len(current), zone, who)

tab_tools, tab_tasks, tab_profiles, tab_intensity = st.tabs(
    [":material/construction: Outils", ":material/checklist: Tâches",
     ":material/groups: Profils", ":material/schedule: Intensité"]
)


def zone_series(compare: bool) -> dict:
    """Zones affichées : la zone choisie seule, ou les trois pour comparer."""
    return users if compare else {zone: current}


def caption_sizes(sizes: dict, who_text: str = who) -> None:
    """Population sous un graphique comparant plusieurs zones."""
    if len(sizes) == 1:
        population_caption(next(iter(sizes.values())), zone, who_text + ", ayant répondu à la question")
    else:
        detail = " · ".join(f"{z} n = {n:,}".replace(",", " ") for z, n in sizes.items())
        st.caption(f"👥 Population : {who_text}, ayant répondu à la question · enquête Stack Overflow 2026 · {detail}")


with tab_tools:
    c1, c2, c3 = st.columns([2, 2, 1])
    catalog = c1.segmented_control("Catalogue", list(TOOL_CATALOGS), default=list(TOOL_CATALOGS)[0],
                                   key="axe2_catalog", required=True)
    top_n = c2.slider("Nombre d'outils affichés", 5, 20, 10, key="axe2_topn")
    compare = c3.toggle("Comparer les zones", value=True, key="axe2_compare")
    cols = TOOL_CATALOGS[catalog]

    table, sizes = compare_zones(zone_series(compare), cols["used"], top=top_n, sort_by=zone)
    st.plotly_chart(bar_chart(table, f"{catalog} : outils les plus utilisés"), width="stretch")
    caption_sizes(sizes)
    if catalog == "Assistants et agents de code":
        st.caption(
            "ℹ️ La question ne propose pas de réponse « aucun » : une case vide peut signifier « aucun outil » "
            "ou « question sautée ». Les parts sont calculées parmi les répondants à la question (borne haute)."
        )

    with st.expander("Intervalles de confiance à 95 % (zone choisie)"):
        detail, n_detail = multiselect_shares(current, cols["used"])
        st.dataframe(
            detail.head(top_n).style.format({"part": "{:.1%}", "ic95_bas": "{:.1%}", "ic95_haut": "{:.1%}"}),
            width="stretch",
        )
        population_caption(n_detail, zone, who + ", ayant répondu à la question")

    st.markdown("#### Fidélité : les utilisateurs veulent-ils continuer ?")
    retention = tool_retention(current, cols["used"], cols["want"]).head(top_n)
    if retention.empty:
        st.info(f"Aucun outil n'atteint {MIN_GROUP_SIZE} utilisateurs pour cette sélection.")
    else:
        fig = bar_chart(retention[["veulent_continuer"]].rename(columns={"veulent_continuer": zone}),
                        "Part des utilisateurs de chaque outil qui veulent continuer (6 prochains mois)")
        st.plotly_chart(fig, width="stretch")
        st.caption(
            f"👥 Population : {who}, utilisateurs de chaque outil ayant répondu aux deux questions · {zone} · "
            f"enquête Stack Overflow 2026 · n par outil de {retention['utilisateurs'].min()} à "
            f"{retention['utilisateurs'].max()} · outils avec moins de {MIN_GROUP_SIZE} utilisateurs exclus"
        )

with tab_tasks:
    c1, c2 = st.columns([3, 1])
    question = c1.segmented_control("Question", list(TASK_QUESTIONS), default=list(TASK_QUESTIONS)[0],
                                    key="axe2_task_q", required=True)
    compare_tasks = c2.toggle("Comparer au Monde", value=zone != "Monde", key="axe2_task_compare")
    column = TASK_QUESTIONS[question]
    # Question posée à tous, pas seulement aux utilisateurs.
    base = pops if column == "KnowAgentDelegate" else users
    base_who = WHO.replace(" utilisateurs d'IA", "") if column == "KnowAgentDelegate" else WHO
    if families or exp_groups:
        base_who = who.replace(WHO, base_who)
    series = {zone: base[zone]}
    if compare_tasks and zone != "Monde":
        series["Monde"] = base["Monde"]
    table, sizes = compare_zones(series, column, labels=TASK_LABELS, top=None, sort_by=zone)
    st.plotly_chart(bar_chart(table, question), width="stretch")
    caption_sizes(sizes, base_who)

with tab_profiles:
    c1, c2 = st.columns(2)
    dimension = c1.segmented_control("Comparer selon", ["Famille de métiers", "Expérience professionnelle"],
                                     default="Famille de métiers", key="axe2_dim", required=True)
    catalog_p = c2.segmented_control("Catalogue ", list(TOOL_CATALOGS), default=list(TOOL_CATALOGS)[0],
                                     key="axe2_catalog_profiles", required=True)
    group_col = "role_family" if dimension == "Famille de métiers" else "exp_group"
    used = TOOL_CATALOGS[catalog_p]["used"]
    options = list(multiselect_shares(current, used)[0].head(8).index)
    table, sizes = shares_by_group(current, used, group_col, options)
    if group_col == "exp_group":
        table = table.reindex([g for g in EXPERIENCE_LABELS if g in table.index])
    st.plotly_chart(heatmap(table, sizes, f"{catalog_p} : part d'utilisateurs par {dimension.lower()}",
                            min_n=MIN_GROUP_SIZE), width="stretch")
    st.caption(
        f"👥 Population : {who}, ayant répondu à la question · {zone} · enquête Stack Overflow 2026 · "
        f"n = {int(sizes.sum()):,} répondants · ".replace(",", " ")
        + f"groupes de moins de {MIN_GROUP_SIZE} répondants masqués"
    )
    if table.isna().all(axis=1).sum() > len(table) / 2:
        st.info("La plupart des groupes sont trop petits ici : passez en Europe ou Monde pour une lecture fiable.")

with tab_intensity:
    c1, c2 = st.columns(2)
    with c1:
        series = {zone: current} if zone == "Monde" else {zone: current, "Monde": users["Monde"]}
        parts, sizes = {}, {}
        for z, d in series.items():
            t, n = single_choice_shares(d, "AIDaily", order=list(DAILY_LABELS), labels=DAILY_LABELS)
            parts[z], sizes[z] = t["part"], n
        st.plotly_chart(bar_chart(pd.DataFrame(parts), "Temps quotidien passé avec l'IA", height=380),
                        width="stretch")
        caption_sizes(sizes, who.replace("utilisateurs d'IA", "utilisateurs quotidiens d'IA"))
    with c2:
        parts, sizes = {}, {}
        for z, d in series.items():
            t, n = single_choice_shares(d, "AIToolSwitch", labels=SWITCH_LABELS)
            parts[z], sizes[z] = t["part"], n
        switch = pd.DataFrame(parts).fillna(0).sort_values(zone, ascending=False).head(8)
        st.plotly_chart(bar_chart(switch, "Changement d'outil IA dans l'année, et raison principale", height=380),
                        width="stretch")
        caption_sizes(sizes)

st.divider()
st.markdown("#### :material/lightbulb: À retenir pour l'ESN")
llm_zone, n_llm = multiselect_shares(current, "LLMHaveWorkedWith")
llm_world, _ = multiselect_shares(users["Monde"], "LLMHaveWorkedWith")
tasks_zone, n_tasks = multiselect_shares(current, "AIWorkCurrentlyUse", labels=TASK_LABELS)
points = [
    f"**{top_tool}** est l'assistant de code le plus cité ({tools_zone['part'].iloc[0]:.0%} des répondants, "
    f"IC95 [{tools_zone['ic95_bas'].iloc[0]:.0%} ; {tools_zone['ic95_haut'].iloc[0]:.0%}]).",
]
most_used = [t for t in tools_zone.index if t in retention_zone.index][:2]
if len(most_used) == 2:
    a, b = most_used
    points.append(
        f"Être utilisé n'est pas être apprécié : {retention_zone.loc[a, 'veulent_continuer']:.0%} des utilisateurs "
        f"de **{a}** veulent continuer, contre {retention_zone.loc[b, 'veulent_continuer']:.0%} pour **{b}**."
    )
if "Mistral AI" in llm_zone.index and zone != "Monde":
    points.append(
        f"**Mistral AI** est cité par {llm_zone.loc['Mistral AI', 'part']:.0%} des répondants en {zone} "
        f"(IC95 [{llm_zone.loc['Mistral AI', 'ic95_bas']:.0%} ; {llm_zone.loc['Mistral AI', 'ic95_haut']:.0%}]), "
        f"contre {llm_world.loc['Mistral AI', 'part']:.0%} dans le monde."
    )
if n_tasks:
    t3 = ", ".join(f"{t.lower()} ({p:.0%})" for t, p in tasks_zone["part"].head(3).items())
    points.append(f"Cas d'usage prioritaires, déjà répandus : {t3}.")
st.markdown("\n".join(f"- {p}" for p in points))
st.caption("Ces constats décrivent des associations observées dans l'enquête, pas des relations de cause à effet.")
volunteer_notice()
