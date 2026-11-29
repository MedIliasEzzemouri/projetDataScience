# Architecture technique — AI Developer Insights 2026

## 1. Objectif du projet

Développer une application interactive permettant à une ESN française de comprendre les usages de l'intelligence artificielle chez les développeurs professionnels.

L'application repose sur les données de l'enquête Stack Overflow Developer Survey 2026.

## 2. Architecture du projet

Le projet repose sur une architecture modulaire séparant le chargement des données, leur préparation, les calculs statistiques, les visualisations et l'interface utilisateur.

| Fichier | Responsabilité |
|---|---|
| `app.py` | Tableau de bord principal (message pour l'ESN et adoption globale) |
| `src/data_loader.py` | Téléchargement automatique et chargement des données 2026 |
| `src/preprocessing.py` | Nettoyage, population des professionnels et statuts d'adoption |
| `src/filters.py` | Filtres géographiques (France / Europe / Monde) et d'expérience |
| `src/analysis.py` | Calcul des indicateurs statistiques du socle et de l'axe 1 |
| `src/visualizations.py` | Création des graphiques Plotly du socle et de l'axe 1 |
| `pages/1_Adoption.py` | Axe 1 : Adoption de l'IA |
| `src/axe2_analysis.py`, `pages/2_Outils.py` | Axe 2 : Outils d'IA et leurs usages |
| `src/analysis_productivite.py`, `src/visualizations_productivite.py`, `pages/3_Productivite.py` | Axe 3 : Productivité et bénéfices de l'IA |
| `src/analysis_confiance.py`, `src/visualizations_confiance.py`, `pages/4_Confiance.py` | Axe 4 : Confiance, risques et freins |
| `src/axe5_analysis.py`, `pages/5_Competences.py` | Axe 5 : Profils, compétences et accompagnement |
| `src/preparation_axes.py`, `src/stats.py`, `src/graphiques_axes.py`, `src/interface_axes.py` | Modules utilitaires partagés (intervalles de Wilson, charte graphique, filtres) |
| `notebooks/` | Exploration autonome des données pour chaque axe |
| `tests/` | Tests automatisés Pytest couvrant les modules de calcul de chaque axe |
| `.streamlit/config.toml` | Configuration graphique du thème sombre |
| `requirements.txt` | Dépendances Python nécessaires |
| `.gitignore` | Exclusion stricte des CSV, de l’environnement virtuel et des caches |
| `README.md` | Guide d'installation, lancement clone frais et synthèse du projet |

## 3. Circulation des données

1. Téléchargement des fichiers CSV depuis le dépôt officiel Stack Overflow (archive 2026).
2. Chargement des fichiers avec Pandas via `src/data_loader.py`.
3. Sélection des développeurs professionnels (`CodeMain`).
4. Classification des réponses concernant l'adoption de l'IA (`AISelect`).
5. Mise en cache mémoire via `@st.cache_data`.
6. Application des filtres sélectionnés (géographie, expérience, profils).
7. Calcul des indicateurs statistiques purs dans les modules `src/` (sans Streamlit).
8. Création des graphiques interactifs avec Plotly.
9. Affichage interactif dans Streamlit avec légendes de population obligatoires.

Le téléchargement est réalisé à la demande lorsque le fichier requis est absent. Les CSV restent dans `data/` ; une connexion Internet est nécessaire au premier téléchargement. Les calculs sont séparés de l’interface afin de permettre les tests unitaires sur des données fictives.

## 4. Population étudiée

Le dataset initial contient 30 903 répondants et 212 variables.

La population professionnelle retenue comprend 23 234 répondants qui déclarent que la création de code constitue une activité principale de leur travail.

Les analyses permettent une comparaison entre la France, l'Europe et le monde.

L'Europe est définie selon une liste de pays élargie, comprenant notamment la Russie et la Turquie. La population mondiale inclut également les répondants dont le pays n'est pas renseigné.

## 5. Méthodologie du socle et de l'axe 1

### 5.1. Classification et indicateurs

`AISelect` est une question à réponses multiples. Les modalités sont séparées par des points-virgules. Une réponse « I don't use AI tools » seule désigne un non-utilisateur ; associée à une autre modalité, elle est considérée comme contradictoire. Une réponse manquante est classée séparément.

| Indicateur | Calcul ou dénominateur |
|---|---|
| Population | Nombre de professionnels dans la sélection |
| Utilisateurs | Nombre de réponses classées « Utilisateur » |
| Taux d’adoption | Utilisateurs / (utilisateurs + non-utilisateurs) × 100 |
| Taux quotidien observé | Utilisateurs déclarant `Daily` pour au moins une des quatre catégories / utilisateurs ayant renseigné au moins une fréquence × 100 |

Les réponses manquantes et contradictoires sont exclues du taux d’adoption. Un taux sans dénominateur valide est indisponible (`NaN`, affiché N/D).

### 5.2. Analyses complémentaires et graphiques

| Analyse | Variable / base de calcul |
|---|---|
| Comparaison géographique de l’adoption | `AISelect`, réponses valides par zone |
| Répartition des statuts | `AISelect`, ensemble des professionnels sélectionnés, y compris réponses manquantes et contradictoires |
| Comparaison de l’usage quotidien | `AIFreq_1` à `AIFreq_4`, utilisateurs avec au moins une fréquence renseignée |
| Fréquence par outil | `AIFreq_1` à `AIFreq_4`, effectifs non manquants propres à chaque catégorie |
| Perspectives d’évolution | `AIWorkExpectMore`, dix tâches les plus citées ; déduplication par couple `ResponseId`/tâche |
| Adoption par expérience | `WorkExp`, tranches 0–2, 3–5, 6–10, 11–20 et plus de 20 ans |
| Temps consacré à l’IA | `AIDaily`, répartition des modalités parmi les réponses non manquantes |

## 6. Gestion du cache

Le tableau de bord et les pages utilisent une fonction `obtenir_donnees()` ou `load_survey()` décorée avec `@st.cache_data`. Le chargement et la préparation initiale sont mis en cache pour éviter leur répétition à chaque interaction utilisateur. Les filtres et indicateurs sont recalculés dynamiquement à chaque modification des widgets.

## 7. Gestion des sessions

Le tableau de bord principal utilise `st.session_state` pour gérer la sélection géographique partagée (`zone`). Les pages d'axes initialisent leurs propres sélecteurs à partir de cet état mémorisé tout en permettant une exploration locale indépendante.

## 8. Tests automatisés

Les tests unitaires réalisés avec Pytest vérifient :
- La classification des réponses et gestion des valeurs manquantes.
- Les calculs d'adoption, de taux quotidien, d'évitement et d'utilité.
- Le masquage des segments à faible effectif.
- Les filtres géographiques et la gestion des populations vides.

Exécution : `python -m pytest tests/ -v`.

## 9. Organisation GitHub

Le travail collectif s'organise avec le socle commun sur la branche principale `main` et une branche dédiée par membre (`axe-1` à `axe-5`), intégrées via Pull Requests.

## 10. Limites méthodologiques générales

L'enquête repose sur des répondants volontaires à un questionnaire en ligne et ne constitue pas un échantillon probabiliste représentatif de l'ensemble des développeurs. Les résultats sont déclaratifs et descriptifs ; ils n'établissent aucun lien de causalité. Les effectifs $N$ sont systématiquement précisés pour chaque analyse.

---

## Axe 1 — Adoption de l'IA
- **Responsable & fichiers :** `pages/1_Adoption.py`, `src/analysis.py`, `src/visualizations.py`, `notebooks/01_exploration.ipynb`.
- **Variables :** `AISelect`, `AIFreq_1..4`, `AIWorkExpectMore`, `WorkExp`, `AIDaily`.
- **Focus ESN :** Établir le retard d'adoption relatif français et qualifier l'intensité de l'usage quotidien.

---

## Axe 2 — Outils et usages de l'IA
- **Responsable & fichiers :** `pages/2_Outils.py`, `src/axe2_analysis.py`, `src/preparation_axes.py`, `src/stats.py`, `src/graphiques_axes.py`, `notebooks/02_outils.ipynb`.
- **Variables :** `AICodeAgentHaveWorkedWith`, `AICodeAgentWantToUseNext6Months`, `LLMHaveWorkedWith`, `LLMWantToWorkWith`, `AIWorkCurrentlyUse`, `KnowAgentDelegate`, `AIDaily`, `AIToolSwitch`.
- **Focus ESN :** Outils dominants, fidélité/rétention des développeurs envers leurs assistants, cas d'usage prioritaires et part de marché de solutions européennes (Mistral AI).

---

## Axe 3 — Productivité et bénéfices
- **Responsable & fichiers :** `pages/3_Productivite.py`, `src/analysis_productivite.py`, `src/visualizations_productivite.py`, `tests/test_analysis_productivite.py`, `notebooks/03_exploration_productivite.ipynb`.
- **Variables :** `AIImpact_1..7` (utilité), `AISat_1..7` (satisfaction), `JobEase`, `JobEaseAI_1..8`, `WorkExp`, `OrgSize`, `ICorPM`, `Usage_quotidien_IA`.
- **Focus ESN :** Détection des gains consensuels (débogage, documentation) vs zones de friction (implémentation), matrice Utilité × Satisfaction, impact perçu sur le quotidien et filtres multi-critères.

---

## Axe 4 — Confiance, risques et freins
- **Responsable & fichiers :** `pages/4_Confiance.py`, `src/analysis_confiance.py`, `src/visualizations_confiance.py`, `tests/test_analysis_confiance.py`, `notebooks/04_confiance_Pierre.ipynb`.
- **Variables :** `AITrust`, `AIAvoid`, `KnowledgeSourceAI`, `KnowAgentTrust`, `AIRetain`, `YearsCode`, `OrgSize`.
- **Focus ESN :** Conditions de confiance (vérifiabilité), motifs d'évitement (compétences, sécurité) et gouvernance des données/mémoire pour un déploiement maîtrisé.

---

## Axe 5 — Profils, compétences et accompagnement
- **Responsable & fichiers :** `pages/5_Competences.py`, `src/axe5_analysis.py`, `notebooks/05_competences.ipynb`, `tests/test_axe5_analysis.py`.
- **Variables :** `LearnAI`, `LearnAIHow`, `AIAvoid`, `AISentiment`, `AIComplex`, `Age`, `WorkExp`, `ICorPM`, `OrgSize`.
- **Focus ESN :** Formation à l'IA en entreprise, disparités générationnelles juniors/seniors et matrice de ciblage des profils prioritaires pour la formation.