# Journal des anomalies

Fichiers analysés :
- regularite_mensuelle_tgv_par_liaisons.csv (SNCF Voyageurs, data.gouv.fr), 12 907 lignes, 26 colonnes, de 2018-01 à 2026-09
- gares_tgv_en_france.csv (Boris Mericskay, data.gouv.fr, licence ODbL), 183 gares

## ANO-01
- Colonnes : Commentaire annulations, Commentaire retards au départ
- Description : colonnes entièrement vides (type float64, aucune valeur)
- Ampleur : 12 907 lignes sur 12 907 (100 %)
- Cause probable : champs prévus par le producteur mais jamais renseignés
- Traitement retenu : colonnes supprimées au nettoyage (fonction nettoyer)
- Impact : aucun indicateur affecté

## ANO-02
- Colonne : Commentaire retards à l'arrivée
- Description : colonne texte presque vide, avec 302 commentaires distincts
- Ampleur : 12 209 lignes sur 12 907 (94,6 %) sans commentaire
- Cause probable : commentaire saisi seulement pour les cas notables
- Traitement retenu : colonne conservée, utilisée pour expliquer certains mois anormaux (Q5)
- Impact : ne sert pas aux indicateurs chiffrés

## ANO-03
- Colonne : Date
- Description : date stockée en texte au format année-mois (exemple : 2018-01)
- Ampleur : 12 907 lignes sur 12 907 (100 %)
- Cause probable : format d'export du CSV
- Traitement retenu : conversion en vraie date dans la fonction nettoyer (src/cleaning.py)
- Impact : indispensable pour toutes les agrégations temporelles

## ANO-04
- Colonne : Nombre de circulations prévues
- Description : valeur 0 (aucune circulation prévue sur la liaison ce mois-là)
- Ampleur : 73 lignes sur 12 907 (0,6 %)
- Cause probable : liaison non programmée ce mois-là (à confirmer dans la documentation du producteur)
- Traitement retenu : lignes conservées et marquées (colonne circulation_nulle), exclues de tout calcul de taux grâce à la fonction pour_taux (division par zéro)
- Impact : taux de retard et d'annulation (Q1, Q2, Q3)

## ANO-05
- Colonnes : Nombre de trains annulés, Nombre de circulations prévues
- Description : plus de trains annulés que de circulations prévues
- Ampleur : 63 lignes sur 12 907 (0,5 %), toutes incluses dans ANO-04
- Cause probable : annulations comptées alors qu'aucune circulation n'est prévue (même cause qu'ANO-04)
- Traitement retenu : exclues des taux d'annulation avec les lignes d'ANO-04
- Impact : taux d'annulation

## ANO-06
- Colonnes : Nombre trains en retard > 30min (et > 60min)
- Description : plus de trains en retard de plus de 60 min que de plus de 30 min, ce qui est impossible ; la colonne > 30 min contient des valeurs négatives (exemples : -4, -1) ou nulles là où des trains ont plus de 60 min de retard
- Ampleur : 354 lignes sur 12 907 (2,7 %), toutes en 2025 (314 National, 40 International)
- Cause probable : rupture de série ou erreur de calcul du producteur en 2025 (à confirmer dans la documentation)
- Traitement retenu : colonne > 30 min non utilisée pour 2025 ; la Q3 s'appuie sur les seuils de 15 et de 60 minutes sur toute la période
- Impact : retards graves (Q3) et toute comparaison de 2025 avec les années précédentes

## ANO-07
- Colonnes : les 6 colonnes « Prct retard pour cause ... »
- Description : la somme des six pourcentages s'écarte de 100 % de plus d'un point
- Ampleur : 281 lignes sur 12 907 (2,2 %) ; 192 n'ont aucun train en retard à l'arrivée (somme égale à 0, donc rien à répartir) ; environ 89 restent à expliquer
- Cause probable : pas de répartition des causes quand il n'y a aucun retard ; cause des 89 autres lignes inconnue
- Traitement retenu : poids des causes calculé en pondérant par le nombre de trains en retard (poids nul sans retard) ; les 89 lignes restantes seront examinées avant le calcul de la Q4
- Impact : poids des causes de retard (Q4)

## ANO-08
- Colonne : Retard moyen trains en retard > 15 (si liaison concurrencée par vol)
- Description : valeur 0 qui peut signifier « non applicable » ou « vrai zéro »
- Ampleur : 209 lignes sur 12 907 (1,6 %), dont 181 sans train en retard à l'arrivée ; environ 28 restent à expliquer
- Cause probable : pas de retard à moyenner ; cause des 28 autres lignes inconnue
- Traitement retenu : colonne non utilisée dans les indicateurs principaux
- Impact : aucun tant que la colonne n'est pas utilisée

## ANO-09
- Fichier : gares_tgv_en_france.csv
- Colonnes : NOM_DEP, NOM_REG, Latitude, Longitude
- Description : 6 gares utilisées par nos trajets sont mal géocodées : Aix-en-Provence TGV (rangée dans l'Ain), Avignon TGV (Bouches-du-Rhône), Besançon Franche-Comté TGV (Rhône), Dijon-Ville (Aube), Marne-la-Vallée - Chessy (Rhône) et Paris-Gare-de-Lyon (Rhône). Mâcon-Ville est aussi fausse (Côtes-d'Armor) mais n'apparaît pas dans nos trajets. Marseille-Saint-Charles et Valence TGV semblent décalées de quelques kilomètres, ce qui est acceptable pour une carte de France et n'est pas corrigé.
- Ampleur : 6 gares utilisées sur 50 (12 %) ; 7 gares sur 183 dans le fichier
- Cause probable : erreur de géocodage des noms de gares (confusion avec des communes homonymes)
- Traitement retenu : correction manuelle dans CORRECTIONS_GARES (src/cleaning.py), coordonnées vérifiées sur une carte
- Impact : vue cartographique et regroupement par région

## ANO-10
- Colonnes : Gare de départ, Gare d'arrivée
- Description : 9 gares n'ont pas de correspondance dans le référentiel : BARCELONA, FRANCFORT, GENEVE, ITALIE, LAUSANNE, MADRID, STUTTGART, ZURICH (étrangères, hors du fichier) et PARIS VAUGIRARD (absente du fichier). ITALIE est un libellé de pays et non une gare.
- Ampleur : 1 622 lignes sur 12 907 (12,6 %) ont au moins une gare sans position : 1 526 du service International (97 % de ce service) et 96 du service National (72 liées à PARIS VAUGIRARD, 24 aux trajets vers BARCELONA, voir ANO-11)
- Précision : les 72 lignes liées à PARIS VAUGIRARD ne concernent que l'année 2018 (6 lignes par mois) ; la gare n'apparaît plus ensuite (ancien nom ou liaison temporaire, à confirmer dans la documentation SNCF)
- Cause probable : le référentiel ne contient que des gares françaises desservies par le TGV
- Traitement retenu : lignes conservées sans coordonnées (jointure à gauche) ; exclues de la carte, présentes dans tous les autres indicateurs
- Impact : vue cartographique uniquement. Les trajets internationaux n'apparaîtront pas sur la carte, ce qui sera signalé dans le tableau de bord

## ANO-11
- Colonnes : Service, Gare de départ, Gare d'arrivée
- Description : les trajets PARIS LYON ↔ BARCELONA sont rangés dans le service « National » alors que la gare est espagnole ; ils n'existent que d'octobre 2025 à septembre 2026 (2 lignes par mois)
- Ampleur : 24 lignes sur 12 907 (0,2 %), soit 2 trajets de 12 lignes chacun
- Cause probable : nouvelle liaison classée à tort en service National à son ouverture (à confirmer)
- Traitement retenu : lignes conservées telles quelles et signalées dans le journal
- Impact : très faible sur les classements du service National (Q1, Q3)

## ANO-12
- Colonnes : Gare de départ, Gare d'arrivée
- Description : une gare notée « 0 » a été signalée par un utilisateur sur data.gouv.fr (mars 2026)
- Ampleur : 0 ligne dans le fichier téléchargé
- Cause probable : erreur corrigée par le producteur depuis
- Traitement retenu : contrôle gardé dans `lignes_utilisables()` au cas où elle reviendrait
- Impact : aucun aujourd'hui
- Source : anomalie relevée par Maya (ANO-09 dans son journal)

## ANO-13
- Colonnes : les 6 colonnes « Prct retard pour cause ... »
- Description : la répartition des causes saute d'une année à l'autre (exemples : « prise en compte voyageurs » 3,7 % en 2019 puis 15,7 % en 2021 ; « gestion trafic » 24,5 % en 2025 puis 11,4 % en 2026)
- Ampleur : années 2021 et 2026 entières
- Cause probable : rupture de série, probable changement de règle d'attribution des causes (à confirmer auprès de la SNCF)
- Traitement retenu : colonnes conservées, limite signalée dans le tableau de bord et le notebook
- Impact : Q4, les comparaisons de causes entre années sont fragiles
- Source : anomalie relevée par Maya (ANO-10 dans son journal)

## Contrôles réalisés sans anomalie
- Doublons exacts : 0
- Doublons fonctionnels (même mois, même service, même liaison) : 0
- Valeurs manquantes dans les colonnes chiffrées : 0
- Période couverte : 2018-01 à 2026-09, soit 105 mois
- Doublons de clé de jointure dans le référentiel des gares : 0
- Lignes avant et après la jointure : 12 907 (aucune ligne ajoutée)