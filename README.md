# Ponctualité des TGV par liaison

Analyse de la ponctualité des TGV (SNCF Voyageurs) et tableau de bord Streamlit. Projet 1 DIA2.

## Contexte
- **Commanditaire** : association régionale d'usagers du train.
- **Question posée** : quelles liaisons TGV sont les moins fiables, la situation s'améliore-t-elle, et quelles causes de retard reviennent le plus ?
- **Sujet retenu** : annexe A, n° 8 (ponctualité ferroviaire).

## Questions analytiques
Détail et validation dans [docs/questions.md](docs/questions.md).
1. Quelles liaisons TGV ont le plus fort taux de retard à l'arrivée ?
2. Le taux de retard s'améliore-t-il ou se dégrade-t-il depuis 2018 ?
3. Les retards graves (plus de 15, 30 et 60 minutes) sont-ils plus fréquents sur certaines liaisons ?
4. Quelles causes de retard reviennent le plus souvent ?
5. Certaines périodes (grèves, travaux, Covid) font-elles apparaître des mois anormaux ?

## Données
| Jeu de données | Producteur | Licence | Rôle |
|---|---|---|---|
| [Régularité mensuelle TGV par liaisons](https://www.data.gouv.fr/datasets/regularite-mensuelle-tgv-par-liaisons) | SNCF Voyageurs | ODbL | Données principales |
| Gares TGV en France (data.gouv.fr) | Boris Mericskay | ODbL | Jointure : position et région des gares |

- **Date de téléchargement** : 03/12/2026 (le script `src/download.py` affiche la date à chaque téléchargement).
- **Périmètre retenu** : janvier 2018 à septembre 2026, 12 907 lignes, 130 liaisons, services National et International.
- Les données brutes ne sont pas versionnées (`data/raw/` est ignoré par Git).

## Installation
Python 3.11 ou supérieur.

```bash
python -m venv .venv
# Windows : .venv\Scripts\activate
# macOS / Linux : source .venv/bin/activate
pip install -r requirements.txt
```

## Reproduire l'analyse
1. Télécharger les données : `python src/download.py`
2. Exécuter `notebooks/01_exploration.ipynb` (profil, nettoyage, jointure)
3. Exécuter `notebooks/02_final.ipynb` (indicateurs, hypothèses, synthèse statistique)
4. Lancer le tableau de bord : `streamlit run app/dashboard.py`

## Organisation du dépôt
- `src/` : téléchargement (`download.py`), nettoyage et jointure (`cleaning.py`), indicateurs (`indicators.py`)
- `notebooks/` : exploration (`01`) et analyse finale (`02`)
- `app/dashboard.py` : tableau de bord Streamlit
- `docs/` : questions, journal des anomalies, journal des décisions, post-mortem

## Résultats principaux
1. **14,7 %** des TGV ayant circulé arrivent en retard sur 2018–2026 (tendance toutes liaisons).
2. La fiabilité varie de **1 à 4** selon la liaison : de 8,4 % (Paris Est → Nancy) à 33,0 % (Italie → Paris Lyon) ; l'axe Sud-Est et l'étoile lyonnaise dominent le haut du classement.
3. **Pas d'amélioration** : après un point bas en 2021 (11,3 %), le taux remonte à 15,1 % en 2025 et 18,7 % sur janvier–septembre 2026.
4. **Aucune cause unique** : causes externes, gestion du trafic, infrastructure et matériel roulant pèsent chacune environ 20 % des retards.
5. **L'été est plus fragile** : 16,3 % de retards en juillet–août contre 14,2 % le reste de l'année (test de Mann-Whitney, p = 0,03).

## Limites
- **Pas de régularité globale** : un même train compte dans plusieurs liaisons ; la SNCF interdit de calculer une régularité globale ou par axe avec ce fichier.
- **Seuil de retard variable** : 5, 10 ou 15 minutes selon la durée du trajet, ce qui rend délicate la comparaison entre liaisons courtes et longues.
- **Retards de plus de 30 et 60 minutes faux en 2025** (valeurs négatives) : 2025 est exclu de ces indicateurs.
- **Répartition des causes instable** en 2021 et 2026 (rupture de série probable).
- **Gares étrangères sans position** : le référentiel des gares ne contient que des gares françaises (jointure incomplète pour le service International).
- **2026 incomplète** et analyse **descriptive** seulement : les chiffres décrivent, ils n'expliquent pas et ne prévoient pas.

Détails : [docs/anomalies.md](docs/anomalies.md) et [docs/decisions.md](docs/decisions.md).
