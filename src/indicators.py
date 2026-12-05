"""Indicateurs de ponctualité TGV (voir docs/decisions.md).

Toutes les fonctions prennent le tableau sorti de cleaning.nettoyer().
Règle commune : on additionne les nombres de trains puis on divise.
On ne fait jamais la moyenne de taux mensuels.
"""
import pandas as pd

PREVUES = "Nombre de circulations prévues"
ANNULES = "Nombre de trains annulés"
RETARD = "Nombre de trains en retard à l'arrivée"
R15 = "Nombre trains en retard > 15min"
R30 = "Nombre trains en retard > 30min"
R60 = "Nombre trains en retard > 60min"
PREFIXE_CAUSE = "Prct retard pour"

SEUIL_CIRCULATIONS = 1000  # D4 : volume minimum pour classer une liaison
ANNEES_GRAVES_EXCLUES = [2025]  # D6 / ANO-06


def colonnes_causes(df):
    """Les 6 colonnes de causes, trouvées par leur début de nom."""
    return [c for c in df.columns if c.startswith(PREFIXE_CAUSE)]


def nom_cause(colonne):
    """'Prct retard pour cause infrastructure' -> 'Infrastructure'."""
    nom = colonne.replace("Prct retard pour causes ", "").replace("Prct retard pour cause ", "")
    return nom[0].upper() + nom[1:]


def lignes_utilisables(df):
    """Lignes où un taux a du sens : des trains ont circulé et les gares sont connues (ANO-04, ANO-09)."""
    circules = df[PREVUES] - df[ANNULES]
    gares_ok = (df["Gare de départ"].astype(str) != "0") & (df["Gare d'arrivée"].astype(str) != "0")
    return df[(df[PREVUES] > 0) & (circules > 0) & gares_ok]


def _totaux(groupe):
    """Somme les nombres de trains d'un groupe et calcule les taux (D1, D6)."""
    circules = (groupe[PREVUES] - groupe[ANNULES]).sum()
    retards = groupe[RETARD].sum()
    hors_2025 = groupe[~groupe["Date"].dt.year.isin(ANNEES_GRAVES_EXCLUES)]
    circ_hors = (hors_2025[PREVUES] - hors_2025[ANNULES]).sum()
    return pd.Series({
        "trains_circules": circules,
        "trains_en_retard": retards,
        "taux_retard": retards / circules if circules else float("nan"),
        "part_retard_15": groupe[R15].sum() / circules if circules else float("nan"),
        "part_retard_30": hors_2025[R30].sum() / circ_hors if circ_hors else float("nan"),
        "part_retard_60": hors_2025[R60].sum() / circ_hors if circ_hors else float("nan"),
        "taux_annulation": groupe[ANNULES].sum() / groupe[PREVUES].sum(),
    })


def taux_retard(df, par=None):
    """Taux de retard pondéré par le nombre de trains ayant circulé.

    par : None (un seul chiffre), une colonne ou une liste de colonnes
    (ex. "Liaison", "Annee", "Mois").
    """
    data = lignes_utilisables(df)
    if par is None:
        return _totaux(data)
    return data.groupby(par).apply(_totaux, include_groups=False).reset_index()


def ajouter_periodes(df):
    """Ajoute les colonnes Annee et Mois (premier jour du mois)."""
    sortie = df.copy()
    sortie["Annee"] = sortie["Date"].dt.year
    sortie["Mois"] = sortie["Date"].dt.to_period("M").dt.to_timestamp()
    return sortie


def classement_liaisons(df, seuil=SEUIL_CIRCULATIONS):
    """Classe les liaisons de la moins fiable (rang 1) à la plus fiable (Q1, Q3).

    Les liaisons avec moins de `seuil` trains ayant circulé sont retirées (D4).
    """
    table = taux_retard(df, par=["Liaison", "Service"])
    duree = lignes_utilisables(df).groupby("Liaison")["Durée moyenne du trajet"].median()
    table["duree_moyenne_min"] = table["Liaison"].map(duree)
    table = table[table["trains_circules"] >= seuil]
    table = table.sort_values("taux_retard", ascending=False).reset_index(drop=True)
    table.insert(0, "rang", range(1, len(table) + 1))
    return table


def poids_causes(df, par=None):
    """Poids de chaque cause dans les retards, en % (Q4, D7).

    Chaque ligne est ramenée à 100 %, puis pondérée par son nombre de trains en retard.
    Renvoie un tableau long : [par...], cause, poids_pct.
    """
    causes = colonnes_causes(df)
    data = lignes_utilisables(df)
    data = data[data[RETARD] > 0].copy()
    somme = data[causes].sum(axis=1)
    data = data[somme > 0]
    parts = data[causes].div(somme[somme > 0], axis=0)
    # nombre de trains en retard attribués à chaque cause
    attribues = parts.mul(data[RETARD], axis=0)
    cles = [] if par is None else ([par] if isinstance(par, str) else list(par))
    attribues[cles] = data[cles]
    if cles:
        total = attribues.groupby(cles)[causes].sum()
    else:
        total = attribues[causes].sum().to_frame().T
    pct = total.div(total.sum(axis=1), axis=0) * 100
    pct.columns = [nom_cause(c) for c in pct.columns]
    longue = pct.reset_index(drop=not cles).melt(id_vars=cles, var_name="cause", value_name="poids_pct")
    return longue.sort_values(cles + ["poids_pct"], ascending=[True] * len(cles) + [False]).reset_index(drop=True)


def mois_anormaux(df):
    """Mois dont le taux de retard (toutes liaisons) dépasse Q3 + 1,5 × IQR (Q5, D8)."""
    mensuel = taux_retard(ajouter_periodes(df), par="Mois")
    q1, q3 = mensuel["taux_retard"].quantile([0.25, 0.75])
    limite = q3 + 1.5 * (q3 - q1)
    mensuel["anormal"] = mensuel["taux_retard"] > limite
    mensuel.attrs["limite"] = limite
    return mensuel
