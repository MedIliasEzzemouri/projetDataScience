# AI Developer Insights 2026

## Présentation du projet

Application interactive d'analyse des données de l'enquête Stack Overflow Developer Survey 2026, développée avec Python et Streamlit.

## Commanditaire

Une entreprise de services du numérique (ESN) française.

## Problématique

Comment une ESN française peut-elle accompagner efficacement l'adoption de l'intelligence artificielle auprès de ses développeurs ?

## Population étudiée

Développeurs professionnels ayant participé à l'enquête Stack Overflow 2026, avec une comparaison entre la France, l'Europe et le monde. La population retenue correspond aux répondants déclarant que la création de code est une activité principale de leur travail (`CodeMain`). Sur 30 903 répondants, 23 234 satisfont ce critère.

## Axes d'analyse

1. Adoption de l'intelligence artificielle.
2. Outils d'IA et leurs usages.
3. Productivité et bénéfices.
4. Confiance, risques et freins.
5. Profils, compétences et accompagnement.

## Technologies utilisées

- Python
- Pandas
- NumPy
- Streamlit
- Plotly
- Jupyter Notebook
- Git et GitHub
- Requests (téléchargement des données)
- Pytest (tests automatisés)

## Installation et lancement

Prérequis : Git, Python 3 (version utilisée lors du développement : 3.14.7), connexion Internet pour le premier téléchargement des données et accès au dépôt GitHub.

Pour tester la contribution de l’axe 1 avant son intégration dans `main` :

```bash
git clone -b axe-1 https://github.com/MedIliasEzzemouri/projetDataScience.git
cd projetDataScience
```

Sous Windows (PowerShell) :

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Sous macOS ou Linux :

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Ouvrir l’adresse locale indiquée par Streamlit (généralement `http://localhost:8501`). Lors du premier lancement, les données nécessaires sont téléchargées automatiquement depuis le [dépôt Stack Overflow Survey](https://github.com/StackExchange/Survey) dans le dossier local `data/`. Les CSV et l’environnement virtuel ne sont pas versionnés. Le premier chargement peut prendre davantage de temps.

Après intégration collective, cloner la branche `main` pour utiliser la version de livraison.

## Utilisation de l’axe 1 — Adoption

Dans le menu latéral, sélectionner **Adoption**, puis une zone géographique et les tranches d’expérience souhaitées. Une case permet d’inclure les expériences non renseignées. Les deux graphiques comparatifs conservent France, Europe et Monde, avec le même filtre d’expérience. Les autres analyses suivent la zone sélectionnée.

La page présente quatre indicateurs, sept graphiques, des tableaux, des interprétations actualisées selon les filtres et des recommandations pour l’ESN. L’année, la population et les effectifs associés aux analyses sont indiqués. Les résultats à faibles effectifs appellent une prudence accrue.

## Tests automatisés

Depuis la racine du projet, après installation des dépendances :

```powershell
.\.venv\Scripts\python.exe -m pytest tests/ -v
```

Sur macOS/Linux, utiliser `.venv/bin/python -m pytest tests/ -v`. Les tests unitaires utilisent des données fictives et ne nécessitent pas le téléchargement du dataset.

## Documentation technique

Consulter [ARCHITECTURE.md](ARCHITECTURE.md) pour les responsabilités des modules, les dénominateurs, le cache, les filtres et les limites méthodologiques.

## Limites de l'étude

L'enquête repose sur des répondants volontaires. Les résultats déclaratifs ne sont pas nécessairement représentatifs de l'ensemble des développeurs. Les effectifs varient selon les questions ; les données manquantes ne sont pas assimilées à des réponses négatives. France, Europe et Monde sont des populations imbriquées. Les écarts observés ne démontrent pas un lien causal.

## Statut du projet

Le socle commun initial et l’axe 1 sont développés. La contribution doit être intégrée à `main` avec les autres axes après revue collective. Cette documentation devra être complétée par les membres responsables des axes 2 à 5 avant la livraison du projet collectif.
