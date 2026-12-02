# Journal des anomalies

## ANO-01
- Colonnes : Commentaire annulations, Commentaire retards au départ
- Description : colonnes entièrement vides (float64, 100 % de valeurs manquantes)
- Ampleur : 12 907 lignes sur 12 907 (100 %)
- Cause probable : champs prévus par le producteur mais jamais renseignés
- Traitement retenu : exclues de l'analyse, signalées
- Impact : aucun indicateur affecté

## ANO-02
- Colonne : Commentaire retards à l'arrivée
- Description : colonne texte presque vide, 302 commentaires distincts
- Ampleur : 12 209 lignes sur 12 907 (94,6 %)
- Cause probable : commentaire saisi seulement pour les cas notables
- Traitement retenu : conservée, utilisée pour expliquer certains mois anormaux (Q5)
- Impact : ne sert pas aux indicateurs chiffrés

## ANO-03
- Colonne : Date
- Description : stockée en texte au format année-mois (exemple : 2018-01)
- Ampleur : 12 907 lignes (100 %)
- Cause probable : format d'export CSV
- Traitement retenu : conversion en date dans src/cleaning.py
- Impact : indispensable pour les agrégations temporelles

## ANO-04
- Colonne : Nombre de circulations prévues
- Description : valeur 0 (aucune circulation prévue sur la liaison ce mois-là)
- Ampleur : 73 lignes sur 12 907 (0,6 %)
- Cause probable : liaison non programmée ce mois-là (à confirmer dans la documentation)
- Traitement retenu : lignes conservées et marquées, exclues de tout calcul de taux (division par zéro)
- Impact : taux de retard et d'annulation (Q1, Q2, Q3)

## ANO-05
- Colonnes : Nombre de trains annulés, Nombre de circulations prévues
- Description : plus de trains annulés que de circulations prévues
- Ampleur : 63 lignes sur 12 907, toutes incluses dans ANO-04
- Cause probable : annulations comptées alors qu'aucune circulation n'est prévue (même cause qu'ANO-04)
- Traitement retenu : exclues des taux d'annulation
- Impact : taux d'annulation

## ANO-06
- Colonnes : Nombre trains en retard > 30min (et > 60min)
- Description : valeurs négatives (ex. -4, -1) ou nulles alors que des trains ont plus de 60 min de retard
- Ampleur : 354 lignes sur 12 907 (2,7 %), toutes en 2025, dont 314 National et 40 International
- Cause probable : rupture de série ou erreur de calcul du producteur en 2025 (à confirmer)
- Traitement retenu : colonne > 30 min non utilisée pour 2025 (à décider après vérification)
- Impact : retards graves (Q3) et toute comparaison 2025 / années précédentes

## ANO-07
- Colonnes : les 6 colonnes « Prct retard pour cause ... »
- Description : la somme des six pourcentages s'écarte de 100 % de plus d'un point
- Ampleur : 281 lignes sur 12 907 (2,2 %), dont 192 sans train en retard à l'arrivée (dont les 73 lignes d'ANO-04) et environ 89 à expliquer
- Cause probable : pas de répartition de causes quand il n'y a aucun retard
- Traitement retenu : pondération par le nombre de trains en retard (poids nul sans retard) ; les 89 autres lignes à examiner
- Impact : poids des causes (Q4)

## ANO-08
- Colonne : Retard moyen trains en retard > 15 (si liaison concurrencée par vol)
- Description : valeur 0 qui peut signifier « non applicable » ou « vrai zéro »
- Ampleur : 209 lignes sur 12 907 (1,6 %), dont 181 sans retard à l'arrivée
- Cause probable : pas de retard à moyenner ; environ 28 lignes restent à expliquer
- Traitement retenu : colonne non utilisée dans les indicateurs principaux
- Impact : aucun si la colonne n'est pas utilisée