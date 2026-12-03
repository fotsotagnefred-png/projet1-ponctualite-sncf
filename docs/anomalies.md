# Journal des anomalies

Une ligne par anomalie. Fichier : `regularite_mensuelle_tgv_par_liaisons.csv` (SNCF Voyageurs), téléchargé le 03/12/2026, 12 907 lignes, janvier 2018 à septembre 2026. Chiffres recalculés dans `notebooks/02_final.ipynb` (section 2).

| ID | Colonne(s) | Description (exemple) | Ampleur | Cause probable | Traitement retenu | Impact sur l'analyse |
|---|---|---|---|---|---|---|
| ANO-01 | Commentaire annulations ; Commentaire retards au départ | Colonnes entièrement vides (NaN partout) | 12 907 lignes (100 %) | Champs prévus par le producteur, jamais remplis | Supprimées dans `nettoyer()` : rien à analyser | Aucun |
| ANO-02 | Commentaire retards à l'arrivée | Texte libre presque toujours vide ; 302 commentaires distincts (ex. « heurt d'un chevreuil par le TGV 6171… ») | 12 209 lignes vides (94,6 %) | Commentaire saisi seulement pour les incidents notables | Conservée, utilisée seulement pour expliquer les mois anormaux | Q5 (explication), aucun chiffre |
| ANO-03 | Date | Date stockée en texte « AAAA-MM » (ex. « 2018-01 ») | 12 907 lignes (100 %) | Format d'export CSV | Convertie en date dans `nettoyer()` | Toutes les agrégations dans le temps |
| ANO-04 | Nombre de circulations prévues | Valeur 0 : aucun train prévu ce mois-là | 73 lignes (0,6 %) | Liaison non programmée : 50 des 73 lignes sont en avril 2020 (confinement), presque toutes les autres en 2020 | Gardées, marquées `circulation_nulle`, exclues des taux : un taux sur 0 train n'a pas de sens | Q1, Q2, Q3 |
| ANO-05 | Nombre de trains annulés ; Nombre de circulations prévues | Plus d'annulés que de prévus (ex. PARIS MONTPARNASSE, 2020-04 : 0 prévu, 8 annulés) | 63 lignes (0,5 %), toutes dans ANO-04 | Annulations comptées sur une liaison non programmée | Exclues avec ANO-04 | Taux d'annulation |
| ANO-06 | Nombre trains en retard > 30min ; > 60min | « > 60 min » plus grand que « > 30 min », parfois « > 30 min » négatif (ex. FRANCFORT → PARIS EST, 2025-01 : > 15 = 27, > 30 = 0, > 60 = 18) | 354 lignes (2,7 %), toutes en 2025, dont 43 valeurs négatives | Rupture de série : erreur de calcul du producteur en 2025 | 2025 exclu des parts > 30 et > 60 min (`indicators.py`) | Q3 ; aucune comparaison 2025 sur ces seuils |
| ANO-07 | Les 6 colonnes « Prct retard pour cause … » | Somme des 6 causes ≠ 100 % (écart > 1 point), souvent 0 | 281 lignes (2,2 %) : 192 sans train en retard, ~89 avec retards | Pas de répartition quand il n'y a pas de retard ; reste non expliqué | Pondération par le nombre de trains en retard (poids nul sans retard) ; chaque ligne ramenée à 100 % | Q4 : effet faible (~89 lignes sur 12 834) |
| ANO-08 | Retard moyen trains en retard > 15 (si liaison concurrencée par vol) | 0 qui peut vouloir dire « sans objet » ou « vrai zéro » | 209 lignes (1,6 %), dont 181 sans retard | Valeur par défaut quand rien n'est à moyenner | Colonne non utilisée | Aucun |
| ANO-09 | Gare de départ ; Gare d'arrivée | Gare notée « 0 », signalée par un utilisateur sur data.gouv.fr (mars 2026) | 0 ligne dans le fichier du 03/12/2026 | Erreur corrigée par le producteur depuis | Contrôle gardé dans `lignes_utilisables()` au cas où elle revienne | Aucun aujourd'hui |
| ANO-10 | Les 6 colonnes « Prct retard pour cause … » | La répartition des causes saute d'une année à l'autre (ex. « prise en compte voyageurs » : 3,7 % en 2019, 15,7 % en 2021 ; « gestion trafic » : 24,5 % en 2025, 11,4 % en 2026) | Années 2021 et 2026 entières | Rupture de série probable : changement de règle d'attribution des causes (à confirmer auprès de la SNCF) | Conservées, signalées dans le tableau de bord et le notebook | Q4 : les comparaisons de causes entre années sont fragiles |

## Points encore ouverts
- ANO-06 : demander à la SNCF (discussion data.gouv.fr) si 2025 sera corrigé.
- ANO-10 : chercher dans la documentation SNCF un changement de méthode d'attribution des causes en 2021 et 2026.
- ANO-07 : examiner les ~89 lignes avec retards dont les causes ne font pas 100 %.
