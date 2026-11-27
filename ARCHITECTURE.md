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

## 3. Circulation des données

1. Téléchargement des fichiers CSV depuis le dépôt officiel Stack Overflow.
2. Chargement des fichiers avec Pandas.
3. Sélection des développeurs professionnels.
4. Classification des réponses concernant l'adoption de l'IA.
5. Application des filtres sélectionnés.
6. Calcul des indicateurs statistiques.
7. Création des graphiques avec Plotly.
8. Affichage interactif dans Streamlit.

## 4. Population étudiée

Le dataset initial contient 30 903 répondants et 212 variables.

La population professionnelle retenue comprend 23 234 répondants qui déclarent que la création de code constitue une activité principale de leur travail.

Les analyses permettent une comparaison entre la France, l'Europe et le monde.

L'Europe est définie selon une liste de pays élargie, comprenant notamment la Russie et la Turquie. La population mondiale inclut également les répondants dont le pays n'est pas renseigné.

## 5. Méthodologie de l'axe 1

La variable AISelect est utilisée pour distinguer quatre catégories :

- Utilisateurs de l'IA.
- Non-utilisateurs.
- Réponses manquantes.
- Réponses contradictoires.

Le taux d'adoption correspond au nombre d'utilisateurs divisé par le nombre de réponses valides, multiplié par 100.

Les réponses manquantes et contradictoires sont exclues du dénominateur.

Le taux d'utilisation quotidienne est calculé parmi les utilisateurs ayant renseigné au moins une fréquence d'utilisation.

## 6. Gestion du cache

Le décorateur @st.cache_data permet de conserver les données préparées en cache afin d'éviter leur rechargement à chaque interaction avec l'application.

Les fichiers CSV sont également conservés localement après leur téléchargement.

## 7. Gestion des sessions

Le tableau de bord principal utilise st.session_state pour gérer la sélection géographique.

La page Adoption utilise ses propres widgets Streamlit pour gérer la zone géographique et les catégories d'expérience professionnelle.

## 8. Tests automatisés

Les tests unitaires réalisés avec Pytest vérifient notamment :

- La classification des réponses.
- La gestion des valeurs manquantes.
- La détection des réponses contradictoires.
- Le calcul du taux d'adoption.
- Le calcul du taux d'utilisation quotidienne.
- Les filtres géographiques.
- La gestion des populations vides.

## 9. Organisation GitHub

La branche main contient le socle commun.

Chaque membre développe son axe sur une branche dédiée.

La branche axe-1 est consacrée à l'analyse de l'adoption de l'intelligence artificielle.

## 10. Limites méthodologiques

L'enquête repose sur des répondants volontaires et ne constitue pas nécessairement un échantillon représentatif de tous les développeurs.

Les résultats sont déclaratifs.

Les populations française, européenne et mondiale se recouvrent.

Les valeurs manquantes peuvent limiter la portée des comparaisons.

Les perspectives d'utilisation future ne constituent pas des prévisions certaines.

## 11. Périmètre actuel

Cette documentation décrit le socle commun initial et l'axe 1. Elle devra être complétée avec les fonctionnalités, fichiers et fonctions des quatre autres axes avant la livraison finale du projet collectif.