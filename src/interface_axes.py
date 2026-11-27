"""Interface commune aux pages des axes 2 et 5 : chargement en cache, zone, population."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.data_loader import charger_donnees
from src.graphiques_axes import inject_css
from src.preparation_axes import SURVEY_YEAR, ZONES, population_label, prepare_survey

ZONE_KEY = "zone_axes"
DEFAULT_ZONE = "France"


@st.cache_data(show_spinner="Chargement de l'enquête Stack Overflow…")
def load_survey() -> pd.DataFrame:
    """Données du socle commun (charger_donnees) préparées pour les axes 2 et 5."""
    return prepare_survey(charger_donnees())


def setup_page(title: str) -> str:
    """Configure la page, applique le style et affiche le choix de zone. Renvoie la zone."""
    st.set_page_config(page_title=f"{title} · AI Developer Insights 2026", layout="wide")
    inject_css()
    return zone_selector()


def zone_selector() -> str:
    """Choix France / Europe / Monde, repris de la page précédente si possible."""
    # Les pages Streamlit effacent les widgets d'une autre page : on garde le choix à part.
    remembered = st.session_state.get("zone_memorisee") or st.session_state.get("zone") or DEFAULT_ZONE
    with st.sidebar:
        zone = st.segmented_control("Zone géographique", ZONES, default=remembered, key=ZONE_KEY,
                                    required=True, help="France ⊂ Europe ⊂ Monde (pays renseigné).")
    st.session_state["zone_memorisee"] = zone
    return zone


def population_caption(n: int, zone: str, who: str = "développeurs professionnels") -> None:
    """Ligne de population sous une figure : qui, quelle année, combien de répondants."""
    st.caption(f"👥 {population_label(n, zone, who=who)}")


def volunteer_notice() -> None:
    """Rappel : répondants volontaires."""
    st.caption(
        f"Enquête Stack Overflow {SURVEY_YEAR} : répondants volontaires à une enquête en ligne. "
        "Les parts décrivent ces répondants, pas l'ensemble des développeurs."
    )
