# Révéler les réseaux derrière la présidentielle

> Contribution au brainstorming. Auteur : _à compléter_
> Cadre : projet de master IA, 2 mois, en groupe

## L'idée en bref

Construire une carte interactive des liens entre élus, candidats et thèmes, à partir de données publiques et gratuites.

**Question centrale :** qui est lié dans les faits, mais presque jamais associé dans les médias ?

| Bloc | Contenu | Statut |
|---|---|---|
| 1. **Parrainages** | Qui parraine qui, et ce qui change d'une élection à l'autre | Socle |
| 2. **Liens cachés** | Prédire les proximités entre élus sans lien direct | Socle |
| 3. **Presse** | Qui est cité avec qui, et sur quels thèmes | Complément |
| 4. **Une option au choix** | Voir plus bas | À voter |

## 1. Parrainages (socle)

- **Données :** open data du Conseil constitutionnel, [2017](https://www.data.gouv.fr/datasets/58b9774c88ee3824533614cb/) et [2022](https://www.data.gouv.fr/datasets/61f109d1fdf76c4be0604d0c/) (13 427 parrainages en 2022).
- **Graphe :** élu → candidat, avec le mandat, le département et la date de publication.
- **Questions :**
  - Quels élus ont changé de camp entre 2017 et 2022 ?
  - Quels candidats partagent les mêmes territoires de parrainage ?
- **Point technique :** les candidats changent d'une élection à l'autre. Il faut donc les regrouper par camp politique pour comparer 2017 et 2022.
- **2027 :** le recueil se termine le 12 mars 2027 ([vie-publique.fr](https://www.vie-publique.fr/election-presidentielle-2027-regles-du-scrutin-role-du-president)). Les premières données pourraient arriver en fin de projet : un bonus, pas une dépendance.

## 2. Liens cachés (socle)

- **Données :** amendements de l'Assemblée nationale (open data). Le lien « auteur → cosignataire » est orienté, daté et rattaché à un texte.
- **Méthode :** Adamic-Adar comme référence, puis node2vec, puis GNN (GraphSAGE).
- **Résultat :** les paires d'élus proches selon le modèle, mais sans lien direct, et les élus qui font le pont entre des camps opposés.
- **Croisement :** les réseaux d'amendements ressemblent-ils à ceux des parrainages ? Cela ne concerne que les députés présents dans les deux sources, à compter dès la semaine 1.

## 3. Noms dans la presse (complément)

- **Données :** GDELT (articles, personnes, thèmes, dates) et Wikidata pour distinguer les homonymes.
- **Lien :** deux noms cités dans les mêmes articles, pondérés par PMI pour que les plus célèbres n'écrasent pas tout.
- **Signe du lien :** soutien, opposition ou neutre, à classer avec un modèle de langue.
- **Apport :** comparer les liens réels (blocs 1 et 2) aux liens visibles dans les médias. C'est la réponse à la question centrale.

## 4. Une seule option à choisir

| Option | Intérêt | Difficulté | Risque principal |
|---|---|---|---|
| **À qui plaît chaque thème** : adhésion par groupe d'électeurs, avec les enquêtes ENEF [2022](https://www.sciencespo.fr/cdsp/en/news/science-ouverte-l-enquete-electorale-2022-du-cevipof-publiee-par-le-cdsp/) et [2024](https://www.sciencespo.fr/cevipof/fr/actualites/science-ouverte-l-enquete-electorale-2024-du-cevipof-publiee-par-le-cdsp/) | Très parlant en démo | Moyenne | Stéréotypes, groupes trop petits |
| **Qui impose les thèmes** : les candidats suivent-ils la presse, ou l'inverse ? | Le plus proche d'une vraie influence | Élevée | Un événement extérieur peut expliquer les deux |
| **Biais politiques des IA** : mêmes questions sur les programmes à plusieurs modèles | Original, peu coûteux | Faible | Résultats sensibles à la formulation |

**Ma préférence :** « À qui plaît chaque thème », à lancer seulement si le socle fonctionne en fin de semaine 5.

## Comment savoir si ça marche

- **Parrainages :** entraîner sur 2017, tester sur 2022, et comparer à une règle simple (l'élu parraine le même camp).
- **Liens cachés :** entraîner sur les premiers mois, prédire les cosignatures des suivants (AUC, précision moyenne, Hits@k).
- **Communautés (Leiden) :** comparer aux groupes politiques connus (NMI, ARI).
- **Presse :** faire annoter environ 300 extraits par deux personnes et mesurer leur accord (kappa de Cohen).
- **Règle commune :** garder un modèle complexe seulement s'il bat la version simple.

**Outils possibles :** Python, DuckDB, NetworkX ou igraph, PyTorch Geometric, Streamlit, Sigma.js.

## Limites et éthique

- **Un parrainage n'est pas toujours un soutien.** Certains élus signent au nom du pluralisme.
- **Proximité n'est pas influence.** On parlera de « proximité » et d'« influence potentielle ».
- **RGPD.** Les opinions politiques sont des données sensibles, même pour des personnalités publiques ([CNIL](https://cnil.fr/fr/recherche-scientifique-hors-sante/focus-certaines-categories-donnees-personnelles)). À valider avec l'école ou son DPO **avant toute collecte**.
- **Pas de prédiction nominative sur les élus locaux.** Résultats par département ou type de mandat.
- **Des groupes, jamais des électeurs individuels.** Pas d'outil de ciblage électoral.
- **GitHub.** Code et résultats agrégés uniquement, sans données brutes ni clés d'API.

## Planning sur 8 semaines

| Semaine | Objectif | Livrable |
|---|---|---|
| 1 | Cadrage, accord RGPD, test des trois sources | Périmètre validé |
| 2 | Collecte, nettoyage, rapprochement des noms | Base de données |
| 3 | Graphe des parrainages et communautés | Première carte |
| 4 | Graphe des amendements, modèles simples | Résultats de référence |
| 5 | node2vec et GNN | Comparaison des modèles |
| 6 | Presse, puis option si le socle fonctionne | Liens réels et liens médiatiques comparés |
| 7 | Interface et analyse | Démo |
| 8 | Rapport, tests, soutenance | Version finale |

## Pistes écartées

- **X / Twitter :** API payante et likes privés.
- **Bluesky :** gratuit, mais trop déséquilibré politiquement (2 députés RN avec un compte actif en janvier 2026, [source](https://www.lejdd.fr/Societe/jequittex-le-petard-mouille-de-la-gauche-morale-166118)).

## Questions pour le groupe

1. Est-on d'accord sur le socle parrainages + liens cachés ?
2. Quelle option choisit-on parmi les trois ?
3. Quels thèmes retenir (3 à 5) ?
4. L'école accepte-t-elle un projet sans réseaux sociaux ?
5. Qui prend en charge les données, le graphe, le NLP et l'interface ?
