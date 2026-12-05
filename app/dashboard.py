"""Tableau de bord : ponctualité des TGV par liaison.

Lancer depuis la racine du projet :
    streamlit run app/dashboard.py
"""
import sys
from pathlib import Path

import altair as alt
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent))
from src import indicators as ind
from src import carte as car  # noqa: E402
from src.cleaning import FICHIER_BRUT, charger_donnees, nettoyer

st.set_page_config(page_title="Ponctualité des TGV", layout="wide")

SOURCE = "Source : SNCF Voyageurs, régularité mensuelle TGV par liaisons (data.gouv.fr, Licence Ouverte)"
PALETTE = "viridis"  # lisible par les personnes daltoniennes


def titre(constat):
    """Titre de graphique qui énonce le constat, avec la source en sous-titre (TB-04)."""
    return alt.TitleParams(constat, subtitle=SOURCE, anchor="start", subtitleFontSize=10)


def pct(valeur):
    return f"{valeur:.1%}".replace(".", ",")


@st.cache_data
def donnees():
    return ind.ajouter_periodes(nettoyer(charger_donnees()))


if not FICHIER_BRUT.exists():
    st.error("Données absentes. Lancez d'abord : python src/download.py")
    st.stop()

df = donnees()

# ---------- Filtres ----------
st.sidebar.header("Filtres")
annees = sorted(df["Annee"].unique())
debut, fin = st.sidebar.select_slider("Période", options=annees, value=(annees[0], annees[-1]))
services = st.sidebar.multiselect("Service", sorted(df["Service"].unique()),
                                  default=sorted(df["Service"].unique()))
seuil = st.sidebar.number_input("Volume minimum pour classer une liaison (trains)",
                                min_value=0, value=ind.SEUIL_CIRCULATIONS, step=500)

vue = df[df["Annee"].between(debut, fin) & df["Service"].isin(services)]
if vue.empty:
    st.warning("Aucune donnée pour ces filtres.")
    st.stop()

st.title("Ponctualité des TGV par liaison")
st.caption(f"Source : SNCF Voyageurs, régularité mensuelle TGV par liaisons. Période {debut}–{fin}.")

# ---------- Chiffres clés ----------
total = ind.taux_retard(vue)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Trains ayant circulé", f"{int(total['trains_circules']):,}".replace(",", " "))
c2.metric("Taux de retard à l'arrivée", pct(total["taux_retard"]))
c3.metric("Part > 15 min", pct(total["part_retard_15"]))
c4.metric("Taux d'annulation", pct(total["taux_annulation"]))
st.caption("Total toutes liaisons = tendance seulement : un même train peut compter dans plusieurs liaisons. "
           "Voir l'onglet Limites.")

mensuel = ind.taux_retard(vue, par="Mois")
pire_mois = mensuel.loc[mensuel["taux_retard"].idxmax()]
st.altair_chart(alt.Chart(mensuel).mark_line(point=True).encode(
    x=alt.X("Mois:T", title="Mois"),
    y=alt.Y("taux_retard:Q", title="Taux de retard à l'arrivée (%)", axis=alt.Axis(format="%")),
    tooltip=[alt.Tooltip("Mois:T", format="%m/%Y"), alt.Tooltip("taux_retard:Q", format=".1%"),
             alt.Tooltip("trains_circules:Q", title="Trains", format=",.0f")],
).properties(title=titre(f"Le pire mois est {pire_mois['Mois']:%m/%Y} avec {pct(pire_mois['taux_retard'])} "
                         "de trains en retard"), height=260, padding={"top": 10}), width="stretch")

st.download_button("Télécharger les données filtrées (CSV)",
                   vue.drop(columns=["Annee", "Mois"]).to_csv(index=False, sep=";").encode("utf-8-sig"),
                   file_name=f"ponctualite_tgv_{debut}_{fin}.csv", mime="text/csv")

onglet_liaisons, onglet_causes, onglet_limites = st.tabs(
    ["Comparaison des liaisons", "Causes de retard", "Limites"])

# ---------- Comparaison entre liaisons (Q1, Q3) ----------
with onglet_liaisons:
    classement = ind.classement_liaisons(vue, seuil=seuil)
    if classement.empty:
        st.info("Aucune liaison n'atteint le volume minimum. Baissez le seuil dans les filtres.")
    else:
        if len(classement) > 5:
            n = st.slider("Nombre de liaisons affichées", 5, min(30, len(classement)), min(10, len(classement)))
        else:
            n = len(classement)
        sens = st.radio("Afficher", ["Les moins fiables", "Les plus fiables"], horizontal=True)
        extrait = classement.head(n) if sens == "Les moins fiables" else classement.tail(n)
        barres = alt.Chart(extrait).mark_bar().encode(
            x=alt.X("taux_retard:Q", title="Taux de retard à l'arrivée (%)", axis=alt.Axis(format="%")),
            y=alt.Y("Liaison:N", sort="-x", title=None, axis=alt.Axis(labelLimit=320)),
            color=alt.Color("Service:N", scale=alt.Scale(scheme=PALETTE)),
            tooltip=["Liaison", "Service", alt.Tooltip("taux_retard:Q", format=".1%"),
                     alt.Tooltip("trains_circules:Q", format=",.0f"),
                     alt.Tooltip("duree_moyenne_min:Q", title="Durée (min)")],
        )
        haut = extrait.iloc[0] if sens == "Les moins fiables" else extrait.iloc[-1]
        constat = (f"{haut['Liaison']} est la liaison la moins fiable ({pct(haut['taux_retard'])} de retards)"
                   if sens == "Les moins fiables" else
                   f"{haut['Liaison']} est la liaison la plus fiable ({pct(haut['taux_retard'])} de retards)")
        st.altair_chart(barres.properties(title=titre(constat)), width="stretch")

        st.subheader("Comparer quelques liaisons dans le temps")
        choix = st.multiselect("Liaisons", classement["Liaison"].tolist(),
                               default=classement["Liaison"].head(3).tolist(), max_selections=5)
        if choix:
            evol = ind.taux_retard(vue[vue["Liaison"].isin(choix)], par=["Liaison", "Annee"])
            courbes = alt.Chart(evol).mark_line(point=True).encode(
                x=alt.X("Annee:O", title="Année"),
                y=alt.Y("taux_retard:Q", title="Taux de retard à l'arrivée (%)", axis=alt.Axis(format="%")),
                color=alt.Color("Liaison:N", scale=alt.Scale(scheme=PALETTE)),
                strokeDash="Liaison:N",
                tooltip=["Liaison", "Annee", alt.Tooltip("taux_retard:Q", format=".1%")],
            )
            derniere = evol[evol["Annee"] == evol["Annee"].max()].sort_values("taux_retard").iloc[-1]
            st.altair_chart(courbes.properties(title=titre(
                f"En {derniere['Annee']}, {derniere['Liaison']} a le plus fort taux de la sélection "
                f"({pct(derniere['taux_retard'])})")), width="stretch")

        st.subheader("Retards graves par liaison")
        graves = extrait[["Liaison", "part_retard_15", "part_retard_30", "part_retard_60"]].melt(
            id_vars="Liaison", var_name="seuil", value_name="part")
        graves["seuil"] = graves["seuil"].map({"part_retard_15": "> 15 min", "part_retard_30": "> 30 min",
                                               "part_retard_60": "> 60 min"})
        st.altair_chart(alt.Chart(graves).mark_bar().encode(
            x=alt.X("part:Q", title="Part des trains ayant circulé", axis=alt.Axis(format="%")),
            y=alt.Y("Liaison:N", title=None, axis=alt.Axis(labelLimit=320)),
            yOffset="seuil:N", color=alt.Color("seuil:N", title="Retard", scale=alt.Scale(scheme=PALETTE)),
            tooltip=["Liaison", "seuil", alt.Tooltip("part:Q", format=".1%")],
        ).properties(title=titre("La plupart des retards restent sous l'heure")), width="stretch")
        st.caption("Parts > 30 et > 60 min calculées sans 2025 (données fausses, ANO-06).")

        tableau = classement.rename(columns={
            "rang": "Rang", "trains_circules": "Trains", "trains_en_retard": "En retard",
            "taux_retard": "Taux de retard", "part_retard_15": "> 15 min", "taux_annulation": "Annulations",
            "duree_moyenne_min": "Durée (min)"})
        st.dataframe(tableau[["Rang", "Liaison", "Service", "Trains", "En retard", "Taux de retard",
                              "> 15 min", "Annulations", "Durée (min)"]].style.format(
            {"Taux de retard": "{:.1%}", "> 15 min": "{:.1%}", "Annulations": "{:.1%}",
             "Trains": "{:,.0f}", "En retard": "{:,.0f}", "Durée (min)": "{:.0f}"}),
            hide_index=True, width="stretch")

# ---------- Causes de retard (Q4) ----------
with onglet_causes:
    liaison_cause = st.selectbox("Périmètre", ["Toutes les liaisons"] + sorted(vue["Liaison"].unique()))
    base = vue if liaison_cause == "Toutes les liaisons" else vue[vue["Liaison"] == liaison_cause]
    causes = ind.poids_causes(base)
    if causes.empty:
        st.info("Aucun train en retard sur ce périmètre.")
    else:
        st.altair_chart(alt.Chart(causes).mark_bar().encode(
            x=alt.X("poids_pct:Q", title="Part des trains en retard (%)"),
            y=alt.Y("cause:N", sort="-x", title=None, axis=alt.Axis(labelLimit=420)),
            tooltip=["cause", alt.Tooltip("poids_pct:Q", format=".1f")],
        ).properties(title=titre(f"Première cause : {causes.iloc[0]['cause'].lower()} "
                                 f"({causes.iloc[0]['poids_pct']:.0f} % des trains en retard)")), width="stretch")
        st.caption("Poids pondéré par le nombre de trains en retard (D7).")

        st.subheader("Évolution des causes par année")
        par_an = ind.poids_causes(base, par="Annee")
        st.altair_chart(alt.Chart(par_an).mark_bar().encode(
            x=alt.X("Annee:O", title="Année"),
            y=alt.Y("poids_pct:Q", title="Part (%)", stack="normalize", axis=alt.Axis(format="%")),
            color=alt.Color("cause:N", title="Cause", scale=alt.Scale(scheme=PALETTE)),
            tooltip=["Annee", "cause", alt.Tooltip("poids_pct:Q", format=".1f")],
        ).properties(title=titre(
            f"En {par_an['Annee'].max()}, la première cause est "
            f"{par_an[par_an['Annee'] == par_an['Annee'].max()].iloc[0]['cause'].lower()}")), width="stretch")
        st.caption("Attention : la répartition change fortement en 2021 et en 2026 (rupture de série possible, ANO-10).")

# ---------- Encart des limites ----------
with onglet_limites:
    st.warning(
        "**À lire avant d'interpréter ces chiffres**\n\n"
        "- **Pas de régularité globale.** Un même TGV compte dans plusieurs liaisons. "
        "La SNCF interdit de calculer une régularité globale ou par axe avec ce fichier.\n"
        "- **Seuil de retard variable.** Un train est en retard au-delà de 5 min (trajet < 1 h 30), "
        "10 min (1 h 30 à 3 h) ou 15 min (> 3 h). Les longues liaisons ont un seuil plus large.\n"
        "- **Retards > 30 et > 60 min faux en 2025** (valeurs négatives) : 2025 est exclu de ces deux parts.\n"
        "- **Causes** : environ 2 % des lignes n'ont pas des causes qui font 100 %. Elles sont ramenées à 100 %. "
        "La répartition change brusquement en 2021 et en 2026 : comparer les années avec prudence.\n"
        "- **Petites liaisons** : sous le volume minimum choisi, elles ne sont pas classées.\n"
        "- **2026 est incomplète** (données jusqu'à septembre).\n"
        "- **Analyse descriptive** : ces chiffres décrivent, ils n'expliquent pas et ne prévoient pas."
    )
    st.markdown("Détails : `docs/decisions.md` et `docs/anomalies.md`.")
st.subheader("Carte des gares d'arrivée")
placees, sans_position = car.donnees_carte(vue, car.charger_gares())
if placees.empty:
    st.info("Aucune gare à placer sur la carte pour ces filtres.")
else:
    pire = placees.loc[placees["taux"].idxmax()]
    nom_pire = pire["Gare d'arrivée"]
    constat = f"{nom_pire} a le taux de retard le plus élevé : {pire['taux']:.1f} %"
    st.altair_chart(
        car.construire_carte(placees).properties(title=titre(constat)),
        width="stretch",
    )
    st.dataframe(
        placees.sort_values("taux", ascending=False)
        .head(10)[["Gare d'arrivée", "NOM_DEP", "taux", "trains"]]
        .rename(columns={"NOM_DEP": "Département", "taux": "Taux de retard (%)"}),
        hide_index=True,
    )
st.caption(
    f"{sans_position:,} trains arrivent dans une gare sans position (gares étrangères, "
    "Paris-Vaugirard) : ils ne figurent pas sur la carte. Source des positions : "
    "« Gares TGV en France » (data.gouv.fr, licence ODbL), 6 gares corrigées à la main. "
    "Voir docs/anomalies.md."
)