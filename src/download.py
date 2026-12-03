"""Télécharge les jeux de données utilisés par l'analyse."""
from datetime import date
from pathlib import Path

import requests

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

SOURCES = {
    "regularite_mensuelle_tgv_par_liaisons.csv": (
        "https://www.data.gouv.fr/api/1/datasets/r/"
        "91fe399d-cafa-4e72-8ba3-56d8717fdad4"
    ),
    "gares_tgv_en_france.csv": (
        "https://www.data.gouv.fr/api/1/datasets/r/"
        "939bfbb2-e5de-4085-894a-61eb6c74312d"
    ),
}


def telecharger(url, destination):
    # Le dossier peut ne pas exister chez un collègue qui vient de cloner
    destination.parent.mkdir(parents=True, exist_ok=True)
    reponse = requests.get(url, timeout=60)
    reponse.raise_for_status()
    if not reponse.content:
        raise RuntimeError(f"Le fichier téléchargé est vide : {url}")
    destination.write_bytes(reponse.content)
    return destination


if __name__ == "__main__":
    for nom, url in SOURCES.items():
        chemin = telecharger(url, RAW_DIR / nom)
        print(f"Source : {url}")
        print(f"Téléchargé le {date.today()} : {chemin}")