# Architecture technique — AI Developer Insights 2026

## 1. Objectif du projet

Développer une application interactive permettant à une ESN française de comprendre les usages de l'intelligence artificielle chez les développeurs professionnels.

L'application repose sur les données de l'enquête Stack Overflow Developer Survey 2026.

## 2. Architecture du projet

Le projet repose sur une architecture modulaire séparant le chargement des données, leur préparation, les calculs statistiques, les visualisations et l'interface utilisateur.

| Fichier | Responsabilité |
|---|---|
| app.py | Tableau de bord principal |
| src/data_loader.py | Téléchargement et chargement des données |
| src/preprocessing.py | Nettoyage et préparation des données |
| src/filters.py | Filtres géographiques et professionnels |
| src/analysis.py | Calcul des indicateurs statistiques |
| src/visualizations.py | Création des graphiques Plotly |
| pages/1_Adoption.py | Analyse interactive de l'adoption de l'IA |
| notebooks/ | Exploration des données |
| tests/test_analysis.py | Tests automatisés |
| .streamlit/config.toml | Configuration graphique |
| requirements.txt | Dépendances Python |
| .gitignore | Exclusion des CSV, de l’environnement virtuel et des fichiers temporaires |
| README.md | Installation, utilisation et lancement des tests |

## 3. Circulation des données

1. Téléchargement des fichiers CSV depuis le dépôt officiel Stack Overflow.
2. Chargement des fichiers avec Pandas.
3. Sélection des développeurs professionnels.
4. Classification des réponses concernant l'adoption de l'IA.
5. Application des filtres sélectionnés.
6. Calcul des indicateurs statistiques.
7. Création des graphiques avec Plotly.
8. Affichage interactif dans Streamlit.

```mermaid
flowchart TD
    A[Source CSV Stack Overflow 2026] --> B[data_loader.py]
    B --> C[preprocessing.py]
    C --> D[Cache Streamlit]
    D --> E[filters.py]
    E --> F[analysis.py]
    F --> G[visualizations.py]
    F --> H[Interface Streamlit]
    G --> H
```

Le téléchargement est réalisé à la demande lorsque le fichier requis est absent. Les CSV restent dans `data/` ; une connexion Internet est nécessaire au premier téléchargement. Les calculs sont séparés de l’interface afin de permettre les tests sur des données fictives.

## 4. Population étudiée

Le dataset initial contient 30 903 répondants et 212 variables.

La population professionnelle retenue comprend 23 234 répondants qui déclarent que la création de code constitue une activité principale de leur travail.

Les analyses permettent une comparaison entre la France, l'Europe et le monde.

L'Europe est définie selon une liste de pays élargie, comprenant notamment la Russie et la Turquie. La population mondiale inclut également les répondants dont le pays n'est pas renseigné.

## 5. Méthodologie de l'axe 1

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
| Fréquence par outil | `AIFreq_1` à `AIFreq_4`, effectifs non manquants propres à chaque catégorie ; les volumes ne sont pas des taux comparables |
| Perspectives d’évolution | `AIWorkExpectMore`, dix tâches les plus citées ; séparation des modalités et déduplication par couple `ResponseId`/tâche ; N = répondants distincts ayant cité au moins une tâche non vide |
| Adoption par expérience | `WorkExp`, tranches 0–2, 3–5, 6–10, 11–20 et plus de 20 ans ; réponses valides par tranche |
| Temps consacré à l’IA | `AIDaily`, répartition des modalités parmi les réponses non manquantes |

Les perspectives sont déclaratives et à réponses multiples ; la somme des citations peut dépasser le nombre de répondants. Le temps consacré à l’IA ne mesure pas un gain de productivité. Les modalités connues sont traduites au niveau de la présentation sans modifier les données sources.

### 5.3. Filtres et interprétations

Le filtre d’expérience est appliqué avant la comparaison géographique. Les graphiques comparatifs conservent les trois zones ; les KPI et les autres graphiques utilisent la zone sélectionnée. Les expériences inconnues peuvent être incluses dans la population générale, mais sont exclues du graphique par tranche.

Les interprétations sont calculées à partir des résultats filtrés. Une population vide entraîne un message explicite et l’arrêt de l’affichage de la page. Un seuil descriptif de 30 réponses est utilisé pour signaler les faibles effectifs ; il ne garantit ni représentativité ni significativité statistique.

## 6. Gestion du cache

Le tableau de bord et la page Adoption utilisent chacun une fonction `obtenir_donnees()` décorée avec `@st.cache_data`. Le chargement et la préparation initiale sont mis en cache pour éviter leur répétition à chaque interaction. Les filtres et les indicateurs sont recalculés après une modification des widgets. Le cache peut être vidé si les données sources changent ; le fichier CSV local doit également être renouvelé si nécessaire.

Les fichiers CSV sont également conservés localement après leur téléchargement.

## 7. Gestion des sessions

Le tableau de bord principal utilise st.session_state pour gérer la sélection géographique.

La page Adoption possède une sélection géographique distincte (`zone_adoption`), un multiselect pour les tranches d’expérience et une case pour les expériences non renseignées. Streamlit conserve les valeurs des widgets lors des réexécutions de la page, selon son cycle de vie. La zone de l’accueil et celle de l’axe 1 ne sont pas synchronisées explicitement.

## 8. Tests automatisés

Les tests unitaires réalisés avec Pytest vérifient notamment :

- La classification des réponses.
- La gestion des valeurs manquantes.
- La détection des réponses contradictoires.
- Le calcul du taux d'adoption.
- Le calcul du taux d'utilisation quotidienne.
- Les filtres géographiques.
- La gestion des populations vides.

La suite initiale comporte 11 tests. Pour les exécuter depuis la racine du projet : `python -m pytest tests/ -v` (dans l’environnement virtuel). Les tests ne nécessitent pas le CSV. Compléter la validation par des essais Streamlit : changement de zone et d’expérience, faibles effectifs, sélection vide et affichage des sept graphiques.

## 9. Organisation GitHub

La branche main contient le socle commun.

Chaque membre développe son axe sur une branche dédiée.

La branche axe-1 est consacrée à l'analyse de l'adoption de l'intelligence artificielle.

## 10. Limites méthodologiques

L'enquête repose sur des répondants volontaires et ne constitue pas nécessairement un échantillon représentatif de tous les développeurs.

Les résultats sont déclaratifs.

Les populations française, européenne et mondiale se recouvrent.

Les valeurs manquantes peuvent limiter la portée des comparaisons.

Les perspectives d'utilisation future ne constituent pas des prévisions certaines. Les résultats sont descriptifs, non pondérés et ne permettent pas d’établir de causalité. Les effectifs et les bases de réponse varient selon les questions. L’analyse porte uniquement sur 2026 ; aucune comparaison temporelle n’est réalisée.

## 11. Périmètre actuel

Cette documentation décrit le socle commun, l'axe 1 et l'axe 4. Elle devra être complétée avec les fonctionnalités, fichiers et fonctions des axes 2, 3 et 5 avant la livraison finale du projet collectif.

---

## Axe 4 — Confiance, risques et freins

### Fonctionnalités
- Niveau de confiance dans les sorties de l'IA, par zone (France, Europe, Monde).
- Confiance selon le profil : ancienneté, taille d'entreprise, usage quotidien de l'IA.
- Importance de l'attribution des sources.
- Motifs d'évitement de l'IA.
- Contrôle des informations fournies à l'IA et de sa mémoire.

### Fichiers et fonctions
- pages/4_Confiance.py : affichage, filtres, légendes de population.
- src/analysis_confiance.py : repartition, calculer_evitement, repartition_motifs, comparer_zones_confiance, ajouter_anciennete, croiser, legende_population. Aucun import de Streamlit.
- src/visualizations_confiance.py : graphiques Plotly.
- tests/test_analysis_confiance.py : tests des fonctions d'analyse.

### Colonnes utilisées
AITrust, AIAvoid, KnowledgeSourceAI, KnowAgentTrust, AIRetain. Segments : Country (via filtrer_zone), YearsCode (tranches), OrgSize, Usage_quotidien_IA.

### Circulation des données
charger_donnees (CSV) puis preparer_donnees (population des professionnels, variables d'adoption) puis ajouter_anciennete et création de la colonne Usage dans obtenir_donnees puis filtrer_zone puis fonctions d'analyse puis graphiques puis page avec légende de population.

### Cache et session
- Cache : obtenir_donnees (@st.cache_data).
- st.session_state : zone_confiance (zone choisie, initialisée depuis la zone de l'accueil) et segment_confiance (segmentation choisie).

### Choix méthodologiques
- Chaque question a son propre nombre de répondants, affiché sous chaque figure.
- Les parts sont calculées sur les réponses valides à la question ; les non-réponses sont exclues.
- Modalités exclues : « Not sure / I do not use AI tools » (AITrust) et « I do not use AI tools or agents for work » (KnowAgentTrust).
- AITrust n'est pas une échelle ordinale : les modalités sont triées par part, sans gradient.
- AIAvoid : la part de répondants citant un motif d'évitement et la répartition des motifs sont deux calculs distincts. Citer un motif ne signifie pas ne pas utiliser l'IA.
- Segments de moins de 30 répondants masqués ; avertissement sous 100 répondants.
- L'Europe inclut la France ; les trois zones se recouvrent.
- Répondants volontaires : les résultats ne sont pas représentatifs de l'ensemble des développeurs.
