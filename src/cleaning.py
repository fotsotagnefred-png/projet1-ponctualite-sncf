"""Chargement, profil et nettoyage des données de régularité TGV."""
from pathlib import Path

import pandas as pd

FICHIER_BRUT = (
    Path(__file__).resolve().parent.parent
    / "data" / "raw" / "regularite_mensuelle_tgv_par_liaisons.csv"
)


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