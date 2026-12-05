"""Chargement, profil et nettoyage des données de régularité TGV."""

import re
import unicodedata
from pathlib import Path

import pandas as pd

FICHIER_BRUT = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "raw"
    / "regularite_mensuelle_tgv_par_liaisons.csv"
)

COLONNES_VIDES = ["Commentaire annulations", "Commentaire retards au départ"]

# Noms de ton fichier qui s'écrivent autrement dans le référentiel des gares
CORRESPONDANCES = {
    "LILLE": "LILLE FLANDRES",
    "MONTPELLIER": "MONTPELLIER SAINT ROCH",
    "METZ": "METZ VILLE",
    "NANCY": "NANCY VILLE",
    "STRASBOURG": "STRASBOURG VILLE",
    "PARIS LYON": "PARIS GARE DE LYON",
    "VALENCE ALIXAN TGV": "VALENCE TGV",
    "MACON LOCHE": "MACON LOCHE TGV",
    "MARNE LA VALLEE": "MARNE LA VALLEE CHESSY",
    "BELLEGARDE (AIN)": "BELLEGARDE",
}

# Gares mal géocodées dans le fichier source (voir ANO-09 dans docs/anomalies.md)
# valeurs : (département, région, latitude, longitude), à vérifier sur une carte
CORRECTIONS_GARES = {
    "AIX EN PROVENCE TGV": (
        "Bouches-du-Rhône",
        "Provence-Alpes-Côte d'Azur",
        43.455,
        5.318,
    ),
    "AVIGNON TGV": ("Vaucluse", "Provence-Alpes-Côte d'Azur", 43.922, 4.786),
    "BESANCON FRANCHE COMTE TGV": ("Doubs", "Bourgogne-Franche-Comté", 47.307, 5.953),
    "DIJON VILLE": ("Côte-d'Or", "Bourgogne-Franche-Comté", 47.323, 5.028),
    "MARNE LA VALLEE CHESSY": ("Seine-et-Marne", "Île-de-France", 48.870, 2.783),
    "PARIS GARE DE LYON": ("Paris", "Île-de-France", 48.844, 2.374),
}


def charger_donnees(chemin=FICHIER_BRUT):
    """Charge le CSV brut tel quel (séparateur point-virgule)."""
    return pd.read_csv(chemin, sep=";")


def profiler(df):
    """Résume chaque colonne : type, valeurs manquantes, valeurs distinctes."""
    return pd.DataFrame(
        {
            "type": df.dtypes.astype(str),
            "manquants": df.isna().sum(),
            "pct_manquants": (df.isna().mean() * 100).round(1),
            "valeurs_distinctes": df.nunique(),
        }
    )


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


def normaliser_nom(nom):
    """Met un nom de gare en majuscules, sans accents, tirets ni abréviations."""
    sans_accent = (
        unicodedata.normalize("NFKD", str(nom)).encode("ascii", "ignore").decode()
    )
    texte = sans_accent.upper().replace("-", " ").replace("'", " ")
    texte = re.sub(r"\bSTE\b", "SAINTE", texte)
    texte = re.sub(r"\bST\b", "SAINT", texte)
    return " ".join(texte.split())


def cle_gare(nom):
    """Clé de jointure : nom normalisé, avec correspondance manuelle si besoin."""
    cle = normaliser_nom(nom)
    return CORRESPONDANCES.get(cle, cle)


def corriger_gares(gares):
    """Ajoute la clé de jointure et corrige les gares mal géocodées."""
    corrigees = gares.drop(columns=["Unnamed: 0"], errors="ignore").copy()
    corrigees["cle"] = corrigees["Nom_Gare"].map(normaliser_nom)
    for cle, (dep, region, lat, lon) in CORRECTIONS_GARES.items():
        masque = corrigees["cle"] == cle
        corrigees.loc[masque, "NOM_DEP"] = dep
        corrigees.loc[masque, "NOM_REG"] = region
        corrigees.loc[masque, "Latitude"] = lat
        corrigees.loc[masque, "Longitude"] = lon
    return corrigees


def joindre_gares(trajets, gares):
    """Ajoute région, département et position des gares de départ et d'arrivée."""
    infos = gares[["cle", "NOM_REG", "NOM_DEP", "Latitude", "Longitude"]]
    resultat = trajets.copy()
    for cote, colonne in [("depart", "Gare de départ"), ("arrivee", "Gare d'arrivée")]:
        a_joindre = infos.rename(
            columns={
                "NOM_REG": f"region_{cote}",
                "NOM_DEP": f"departement_{cote}",
                "Latitude": f"lat_{cote}",
                "Longitude": f"lon_{cote}",
            }
        )
        resultat = resultat.assign(cle=resultat[colonne].map(cle_gare))
        resultat = resultat.merge(a_joindre, on="cle", how="left").drop(columns="cle")
    return resultat
