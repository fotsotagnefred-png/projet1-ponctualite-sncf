# Questions analytiques

Commanditaire : association régionale d'usagers du train.
Besoin exprimé : savoir quelles liaisons sont les moins fiables, si la situation s'améliore et quelles causes reviennent.

## Q1. Quelles liaisons TGV ont le plus fort taux de retard à l'arrivée ?
- Colonnes : gare de départ, gare d'arrivée, circulations prévues, trains annulés, trains en retard à l'arrivée
- Indicateur : trains en retard / circulations prévues, calculé sur toute la période et non en faisant la moyenne des taux mensuels

## Q2. Le taux de retard s'améliore-t-il ou se dégrade-t-il depuis 2018 ?
- Colonnes : mois, circulations prévues, trains en retard à l'arrivée
- Indicateur : taux de retard par mois et par année, pondéré par le nombre de circulations

## Q3. Les retards graves (plus de 15, 30 et 60 minutes) sont-ils plus fréquents sur certaines liaisons ?
- Colonnes : nombre de trains en retard de plus de 15, 30 et 60 minutes, retard moyen, circulations prévues
- Indicateur : part des trains en retard de plus de 15, 30 et 60 minutes

## Q4. Quelles causes de retard reviennent le plus souvent ?
- Colonnes : répartition des causes de retard en pourcentage (infrastructure, matériel roulant, causes externes, gestion du trafic), trains en retard à l'arrivée
- Indicateur : poids de chaque cause, pondéré par le nombre de trains en retard

## Q5. Certaines périodes (grèves, travaux, Covid) font-elles apparaître des mois anormaux ?
- Colonnes : mois, taux de retard, trains annulés
- Indicateur : mois dont le taux sort de la fourchette habituelle (méthode à préciser)

## Remarques
- Les noms exacts des colonnes seront confirmés après le profil des données.
- La régularité globale n'est pas la moyenne des liaisons : un même train compte dans plusieurs liaisons.
- Aucune modélisation prédictive : le périmètre est descriptif.

## Relecture et validation (Maya)

Les cinq questions répondent au besoin du commanditaire et peuvent toutes être calculées avec les colonnes du fichier (noms confirmés par le profil du notebook 01). Elles sont validées avec les précisions suivantes, reprises dans `docs/decisions.md`.

| Question | Statut | Précision apportée |
|---|---|---|
| Q1 | Validée, à ajuster | Le dénominateur devient les **trains ayant circulé** (prévues − annulés), comme dans la définition SNCF de la régularité. Les liaisons avec trop peu de circulations sont écartées du classement (seuil dans `decisions.md`). |
| Q2 | Validée | Taux pondéré par les circulations, par mois et par année. Attention : l'année 2026 est incomplète (jusqu'à septembre). |
| Q3 | Validée, avec réserve | Les colonnes « > 30 min » et « > 60 min » sont fausses en 2025 (ANO-06) : 2025 est exclu de ces deux parts. Le seuil « > 15 min » est fixe, alors que le seuil « en retard » de la SNCF dépend de la durée du trajet (5, 10 ou 15 min). |
| Q4 | Validée | Poids de chaque cause pondéré par le nombre de trains en retard. Une ligne sans retard pèse zéro (ANO-07). |
| Q5 | Validée, méthode précisée | Un mois est « anormal » si son taux de retard (toutes liaisons, pondéré) dépasse Q3 + 1,5 × écart interquartile des taux mensuels. Les commentaires de retard servent à l'expliquer (ANO-02). |

Hors périmètre confirmé : régularité globale TGV et régularité par axe (interdites par la SNCF avec ce fichier), prévision.
