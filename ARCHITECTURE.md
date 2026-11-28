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