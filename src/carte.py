"""Prépare et dessine la carte des gares d'arrivée (taux de retard)."""

from pathlib import Path

import altair as alt
import pandas as pd

from src.cleaning import cle_gare, corriger_gares

FICHIER_GARES = (
    Path(__file__).resolve().parent.parent / "data" / "raw" / "gares_tgv_en_france.csv"
)
RETARD = "Nombre de trains en retard à l'arrivée"


def charger_gares(chemin=FICHIER_GARES):
    """Charge le référentiel des gares et corrige les gares mal géocodées."""
    return corriger_gares(pd.read_csv(chemin, encoding="latin-1"))


def donnees_carte(trajets, gares):
    """Taux de retard par gare d'arrivée, avec la position de la gare.

    Renvoie les gares placées et le nombre de trains dont la gare n'a pas de position.
    """
    utiles = trajets.copy()
    utiles["circule"] = (
        utiles["Nombre de circulations prévues"] - utiles["Nombre de trains annulés"]
    )
    utiles = utiles[utiles["circule"] > 0]
    par_gare = (
        utiles.groupby("Gare d'arrivée")
        .agg(trains=("circule", "sum"), retards=(RETARD, "sum"))
        .reset_index()
    )
    par_gare["taux"] = par_gare["retards"] / par_gare["trains"] * 100
    par_gare["cle"] = par_gare["Gare d'arrivée"].map(cle_gare)
    infos = gares[["cle", "NOM_DEP", "Latitude", "Longitude"]]
    jointe = par_gare.merge(infos, on="cle", how="left")
    sans_position = int(jointe.loc[jointe["Latitude"].isna(), "trains"].sum())
    return jointe.dropna(subset=["Latitude", "Longitude"]), sans_position


def construire_carte(placees):
    """Cercles : taille = trains ayant circulé, couleur (viridis) = taux de retard."""
    return (
        alt.Chart(placees)
        .mark_circle(opacity=0.85, stroke="white", strokeWidth=0.5)
        .encode(
            longitude="Longitude:Q",
            latitude="Latitude:Q",
            size=alt.Size(
                "trains:Q",
                title="Trains ayant circulé",
                scale=alt.Scale(range=[30, 800]),
            ),
            color=alt.Color(
                "taux:Q",
                title="Taux de retard (%)",
                scale=alt.Scale(scheme="viridis"),
            ),
            tooltip=[
                alt.Tooltip("Gare d'arrivée:N", title="Gare"),
                alt.Tooltip("NOM_DEP:N", title="Département"),
                alt.Tooltip("taux:Q", title="Taux de retard (%)", format=".1f"),
                alt.Tooltip("trains:Q", title="Trains ayant circulé", format=",.0f"),
            ],
        )
        .project(type="mercator", scale=2500, center=[2.5, 46.7])
        .properties(width=650, height=600)
    )
