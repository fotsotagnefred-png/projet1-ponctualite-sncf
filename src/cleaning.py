"""Chargement, profil et nettoyage des données de régularité TGV."""
from pathlib import Path

import pandas as pd

FICHIER_BRUT = (
    Path(__file__).resolve().parent.parent
    / "data" / "raw" / "regularite_mensuelle_tgv_par_liaisons.csv"
)

COLONNES_VIDES = ["Commentaire annulations", "Commentaire retards au départ"]


def charger_donnees(chemin=FICHIER_BRUT):
    """Charge le CSV brut tel quel (séparateur point-virgule)."""
    return pd.read_csv(chemin, sep=";")


def profiler(df):
    """Résume chaque colonne : type, valeurs manquantes, valeurs distinctes."""
    return pd.DataFrame({
        "type": df.dtypes.astype(str),
        "manquants": df.isna().sum(),
        "pct_manquants": (df.isna().mean() * 100).round(1),
        "valeurs_distinctes": df.nunique(),
    })


def nettoyer(df):
    """Type les colonnes et marque les lignes à risque, sans rien supprimer."""
    propre = df.drop(columns=COLONNES_VIDES).copy()
    propre["Date"] = pd.to_datetime(propre["Date"], format="%Y-%m")
    propre["Liaison"] = propre["Gare de départ"] + " → " + propre["Gare d'arrivée"]
    # Marque ANO-04 : on garde la ligne mais on l'écartera des taux
    propre["circulation_nulle"] = propre["Nombre de circulations prévues"] == 0
    return propre


def pour_taux(df):
    """Garde les lignes où un taux de retard est calculable."""
    return df[~df["circulation_nulle"]]