# AI Developer Insights 2026

## L'équipe du projet

- Elise Bonnuit — elise.bonnuit@edu.ece.fr
- Ilias Ezzemouri- mohamedilias.ezzemouri@edu.ece.fr
- Pierre Saguin- pierre.saguin@edu.ece.fr
-Adrien Delavaut- adrien.delavaut@edu.ece.fr

## Présentation du projet

Application interactive d'analyse des données de l'enquête Stack Overflow Developer Survey 2026, développée avec Python et Streamlit.

## Commanditaire

Une entreprise de services du numérique (ESN) française.

## Problématique

Comment une ESN française peut-elle accompagner efficacement l'adoption de l'intelligence artificielle auprès de ses développeurs ?

## Population étudiée

Développeurs professionnels ayant participé à l'enquête Stack Overflow 2026, avec une comparaison entre la France, l'Europe et le monde. La population retenue correspond aux répondants déclarant que la création de code est une activité principale de leur travail (`CodeMain`). Sur 30 903 répondants, 23 234 satisfont ce critère.

## Axes d'analyse

1. **Adoption de l'intelligence artificielle** (`pages/1_Adoption.py`) : taux d'adoption, fréquence d'usage quotidien, temps d'usage journalier et perspectives.
2. **Outils d'IA et leurs usages** (`pages/2_Outils.py`) : catalogue d'assistants de code et LLM, rétention/fidélité, tâches déléguées et motifs de changement.
3. **Productivité et bénéfices** (`pages/3_Productivite.py`) : utilité perçue vs évolution de la satisfaction par tâche, facteurs de facilitation (`JobEase`) et filtres croisés.
4. **Confiance, risques et freins** (`pages/4_Confiance.py`) : confiance dans les sorties générées, attribution des sources, motifs d'évitement et contrôle des données/mémoire.
5. **Profils, compétences et accompagnement** (`pages/5_Competences.py`) : formation à l'IA au travail, disparités générationnelles juniors/seniors et ciblage des profils à accompagner.

## Technologies utilisées

- Python 3 (3.14+)
- Pandas & NumPy
- Streamlit
- Plotly
- Jupyter Notebook
- Git et GitHub
- Requests (téléchargement automatique des données)
- Pytest (suite de tests unitaires automatisés)

## Installation et lancement (Clone frais)

Prérequis : Git, Python 3, connexion Internet pour le premier téléchargement des données et accès au dépôt GitHub.
