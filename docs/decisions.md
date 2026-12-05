# Décisions

## 1. Ce que dit la documentation SNCF (résumé)

Source : fiche « Régularité mensuelle TGV par liaisons » (SNCF Voyageurs, data.gouv.fr / ressources.data.sncf.com, licence ODbL), consultée le 3 décembre 2026. Fichier téléchargé le 3 décembre 2026.

**Régularité.** C'est le nombre de trains à l'heure à leur terminus divisé par le nombre total de trains ayant circulé. La SNCF la calcule de façon « composite » : le seuil dépend de la durée du trajet.

**Seuils de retard (au terminus).** Un train est à l'heure si son retard est :

| Durée du trajet | Le train est à l'heure si le retard est |
|---|---|
| moins de 1 h 30 | inférieur à 5 min |
| entre 1 h 30 et 3 h | inférieur à 10 min |
| plus de 3 h | inférieur à 15 min |

Donc un « train en retard à l'arrivée » dans ce fichier n'a pas le même seuil sur toutes les liaisons.

**Mesure.** Les heures d'arrivée viennent de capteurs à l'entrée de la gare (exceptionnellement d'un suivi manuel). Les retards sont arrondis à la minute inférieure.

**Régularité globale.** Un même TGV peut compter dans plusieurs liaisons, mais une seule fois dans la régularité globale. La régularité globale n'est ni la moyenne des axes ni la moyenne des liaisons. La SNCF interdit d'utiliser ce fichier pour calculer une régularité globale ou par axe : il faut utiliser les jeux « Régularité mensuelle TGV globale » et « par axe ».

**Périmètre international.** D'après la fiche « par axe », l'international regroupe les trains SNCF (SVI, Alleo, Lyria, Elipsos) ; Thalys et Eurostar ne sont pas comptés.

## 2. Décisions du projet

| N° | Date | Décision | Pourquoi |
|---|---|---|---|
| D1 | 03/12/2026 | Taux de retard = trains en retard à l'arrivée / trains ayant circulé (prévues − annulés), calculé en additionnant les nombres sur la période, jamais en faisant la moyenne de taux mensuels. | Même dénominateur que la régularité SNCF. La somme pondère automatiquement par le nombre de trains. |
| D2 | 03/12/2026 | On ne calcule aucune régularité « globale » ou « par axe ». Le total « toutes liaisons » est affiché comme une **tendance**, avec la mention qu'un train peut y compter plusieurs fois. | Règle de la SNCF (section 1). |
| D3 | 03/12/2026 | Lignes sans circulation (ANO-04) gardées mais exclues des taux. | Division par zéro. |
| D4 | 03/12/2026 | Classement des liaisons : seules les liaisons avec au moins 1 000 trains ayant circulé sur la période sélectionnée. | Sur une petite liaison, quelques trains changent beaucoup le taux. |
| D5 | 03/12/2026 | Comparer des liaisons de durées différentes avec prudence : le seuil de retard n'est pas le même (5, 10 ou 15 min). | Section 1. Signalé dans l'encart des limites du tableau de bord. |
| D6 | 03/12/2026 | Parts > 30 min et > 60 min calculées sans 2025. | ANO-06. |
| D7 | 03/12/2026 | Poids des causes = moyenne des pourcentages pondérée par le nombre de trains en retard. Chaque ligne est d'abord ramenée à 100 % quand la somme de ses causes est positive. | ANO-07 : certaines lignes ne font pas 100 %. |
| D8 | 03/12/2026 | Mois anormal : taux mensuel > Q3 + 1,5 × écart interquartile. | Règle simple et connue (boîte à moustaches), sans hypothèse de loi. |
| D9 | 03/12/2026 | Hypothèses testées avec des tests sur les rangs (Kruskal-Wallis, Mann-Whitney, Spearman), seuil 5 %. | Les taux ne suivent pas une loi normale et certains mois sont extrêmes. |
| D10 | 03/12/2026 | Pour décrire un mois « typique » d'une liaison, on utilise la médiane, pas la moyenne. | La moyenne (14,9 %) est tirée vers le haut par quelques mois extrêmes ; la médiane vaut 13,4 %. |
