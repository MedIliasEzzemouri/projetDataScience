"""Axe 2 : outils et usages de l'IA. Sans Streamlit.

Dénominateur : utilisateurs d'IA ayant répondu à la question.
Pas de réponse « aucun » pour les assistants de code : parts = borne haute.
"""

from __future__ import annotations

import pandas as pd

# Réexportées pour garder les imports existants.
from src.preparation_axes import (  # noqa: F401
    MIN_GROUP_SIZE, OTHER_ROLES, ROLE_FAMILIES, add_role_family, filter_profiles,
    role_family_options, split_multiselect,
)
from src.stats import (  # noqa: F401
    compare_zones, multiselect_shares, shares_by_group, single_choice_shares, wilson_interval,
)

TOOL_CATALOGS = {
    "Assistants et agents de code": {
        "used": "AICodeAgentHaveWorkedWith",
        "want": "AICodeAgentWantToUseNext6Months",
    },
    "Fournisseurs de modèles (LLM)": {
        "used": "LLMHaveWorkedWith",
        "want": "LLMWantToWorkWith",
    },
}

# Traductions pour l'interface.
TOOL_TYPE_LABELS = {
    "AI coding assistants or coding agents": "Assistants / agents de code",
    "General-purpose AI chat tools": "Chat IA généraliste",
    "AI agents or automated workflows": "Agents / workflows automatisés",
    "Internal AI tools built by my company": "Outils IA internes",
}

TASK_LABELS = {
    # AIWorkCurrentlyUse
    "Generating code in a familiar area": "Générer du code dans un domaine maîtrisé",
    "Debugging, troubleshooting, or refactoring code": "Déboguer, diagnostiquer, refactorer",
    "Writing or improving tests": "Écrire ou améliorer des tests",
    "Answering straightforward technical questions": "Questions techniques simples",
    "Generating code in an unfamiliar area": "Générer du code dans un domaine peu connu",
    "Writing documentation, comments, or knowledge base content": "Documentation et commentaires",
    "Understanding or onboarding to a new codebase": "Comprendre une nouvelle base de code",
    "Answering complex or ambiguous technical questions": "Questions techniques complexes",
    "Architecture or technical design exploration": "Explorer l'architecture / la conception",
    "Searching, summarizing, or interpreting internal knowledge": "Rechercher dans la connaissance interne",
    "Reviewing code, pull requests, or design decisions": "Revue de code et de pull requests",
    "Analyzing data, logs, metrics, or query results": "Analyser données, logs, métriques",
    "Finding or fixing security issues": "Trouver / corriger des failles de sécurité",
    "Product, UX, or visual design": "Design produit, UX ou visuel",
    "Creating or configuring development/test environments": "Configurer des environnements dev/test",
    "Writing tickets, requirements, plans, or project updates": "Rédiger tickets, specs, plans",
    "Writing emails, messages, summaries, or other communication": "Rédiger e-mails et communications",
    "Deploying, operating, or troubleshooting production systems": "Déployer / exploiter la production",
    "Generating visual, audio, or multimedia elements": "Générer des contenus multimédias",
    # KnowAgentDelegate
    "Writing, editing, or generating code": "Écrire, modifier, générer du code",
    "Debugging or troubleshooting": "Déboguer / diagnostiquer",
    "Writing or maintaining tests": "Écrire ou maintenir des tests",
    "Writing or updating documentation": "Rédiger la documentation",
    "Reviewing code, pull requests, or technical changes": "Revue de code et de pull requests",
    "Making technical design or architecture decisions": "Décisions d'architecture",
    "Investigating an incident, outage, or production issue": "Enquêter sur un incident de production",
    "Planning, scoping, or estimating work": "Planifier et estimer le travail",
    "Answering questions from teammates, customers, users, or stakeholders": "Répondre à l'équipe ou aux clients",
    "Analyzing data, reports, or business metrics": "Analyser des indicateurs métier",
    "Onboarding to a new project, tool, system, or codebase": "S'intégrer à un nouveau projet",
    "Finding or fixing security, privacy, or compliance issues": "Sécurité, confidentialité, conformité",
    "Changing production code, systems, or infrastructure": "Modifier la production / l'infrastructure",
    "Maintaining dependencies, packages, or development environments": "Maintenir dépendances et environnements",
    "Monitoring systems, logs, metrics, or alerts": "Surveiller systèmes et alertes",
    "Deploying or releasing software": "Déployer / livrer",
    "Coordinating work across teams or functions": "Coordonner entre équipes",
    "None of the above": "Aucune de ces tâches",
}

TASK_QUESTIONS = {
    "Tâches où l'IA est déjà utilisée": "AIWorkCurrentlyUse",
    "Tâches déléguées à un agent (30 derniers jours)": "KnowAgentDelegate",
}

DAILY_LABELS = {
    "<1 hour and not every day": "< 1 h, pas tous les jours",
    "<1 hour every day": "< 1 h par jour",
    "1-2 hours/day": "1 à 2 h par jour",
    "2-4 hours/day": "2 à 4 h par jour",
    "4+ hours/day": "4 h et plus par jour",
}

SWITCH_LABELS = {
    "No": "Non, pas de changement",
    "Yes — better output quality": "Meilleure qualité des réponses",
    "Yes — my organization required or recommended a different tool": "Imposé / recommandé par l'organisation",
    "Yes — better integration with my workflow or development environment": "Meilleure intégration à l'environnement",
    "Yes — lower cost": "Coût plus faible",
    "Yes — better support for agents, automation, or coding workflows": "Meilleur support des agents",
    "Yes — another reason (write in)": "Autre raison",
    "Yes — the previous tool became too expensive, limited, or unavailable": "Ancien outil trop cher ou indisponible",
    "Yes — access to a preferred model or provider": "Accès à un modèle préféré",
    "Yes — better security, privacy, or compliance": "Sécurité / conformité",
    "Yes — for a specific feature": "Fonctionnalité spécifique",
    "Not applicable — I do not use AI tools for work": "Non concerné",
}


def ai_users(population: pd.DataFrame) -> pd.DataFrame:
    """Utilisateurs d'IA de la population (uses_ai == True)."""
    return population[population["uses_ai"].fillna(False).astype(bool)]


def tool_retention(
    data: pd.DataFrame,
    used_column: str,
    want_column: str,
    min_users: int = MIN_GROUP_SIZE,
) -> pd.DataFrame:
    """Fidélité : parmi les utilisateurs d'un outil, part qui veut continuer à l'utiliser."""
    d = data[data[used_column].notna() & data[want_column].notna()]
    used = split_multiselect(d[used_column])
    want = split_multiselect(d[want_column])
    rows = []
    for tool in used.explode().value_counts().index:
        is_user = used.map(lambda items, t=tool: t in items)
        n = int(is_user.sum())
        if n < min_users:
            continue
        keep = int(want[is_user].map(lambda items, t=tool: t in items).sum())
        low, high = wilson_interval(keep, n)
        rows.append({"outil": tool, "utilisateurs": n, "veulent_continuer": keep / n,
                     "ic95_bas": low, "ic95_haut": high})
    columns = ["utilisateurs", "veulent_continuer", "ic95_bas", "ic95_haut"]
    if not rows:
        return pd.DataFrame(columns=columns)
    return pd.DataFrame(rows).set_index("outil").sort_values("veulent_continuer", ascending=False)
