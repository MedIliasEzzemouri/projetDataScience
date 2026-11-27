from pathlib import Path

import pandas as pd
import requests


# Chemins des fichiers
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

DATA_FILE = DATA_DIR / "survey_results_public.csv"
SCHEMA_FILE = DATA_DIR / "survey_results_schema.csv"


# Source officielle Stack Overflow 2026
BASE_URL = (
    "https://media.githubusercontent.com/media/"
    "StackExchange/Survey/main/packages/archive/2026/"
)

DATA_URL = BASE_URL + "survey_results_public.csv"
SCHEMA_URL = BASE_URL + "survey_results_schema.csv"


def telecharger_fichier(url, destination):
    """Télécharge un fichier s'il n'existe pas."""

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if destination.exists():
        return

    fichier_temp = destination.with_suffix(".tmp")

    with requests.get(
        url, stream=True, timeout=120
    ) as response:

        response.raise_for_status()

        with open(fichier_temp, "wb") as fichier:
            for bloc in response.iter_content(
                chunk_size=8192
            ):
                fichier.write(bloc)

    fichier_temp.replace(destination)


def charger_donnees():
    """Charge les réponses de l'enquête 2026."""

    telecharger_fichier(DATA_URL, DATA_FILE)

    return pd.read_csv(
        DATA_FILE,
        low_memory=False
    )


def charger_schema():
    """Charge la documentation des questions."""

    telecharger_fichier(SCHEMA_URL, SCHEMA_FILE)

    return pd.read_csv(SCHEMA_FILE)