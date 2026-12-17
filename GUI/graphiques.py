"""Figures interactives et diagramme de procédé."""

from dataclasses import replace

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from Python.analyse import TOTAL_ENERGIE, identifiant, indicateurs
from Python.simulation import Parametres, Resultat, nickel, simuler
from Python.solubilite import points, solubilite

COULEURS = ("#087D70", "#265A9A", "#BB6B28", "#7656A5", "#298496", "#896845")
PX = {"color_discrete_sequence": COULEURS}
CONFIG = {
    "displaylogo": False,
    "toImageButtonOptions": {"format": "png", "scale": 2, "filename": "G11-figure"},
    "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"],
}


def montrer(fig: go.Figure, p: Parametres, cle: str, interpretation: str) -> None:
    fig.update_layout(
        template="plotly_white", margin={"l": 35, "r": 28, "b": 42, "t": 65},
        height=400, colorway=COULEURS, separators=", ",
        font={"family": "Arial, sans-serif", "color": "#183444"}, legend_title_text=None,
    )
    fichier = f"G11-{cle}-{identifiant(p)}"
    config = {**CONFIG, "toImageButtonOptions": {**CONFIG["toImageButtonOptions"], "filename": fichier}}
    st.plotly_chart(fig, width="stretch", config=config, key=f"fig-{cle}")
    st.caption(f"{interpretation} · Scénario {identifiant(p)}")


@st.cache_data(show_spinner=False)
def balayage(p: Parametres, variable: str, valeurs: tuple) -> pd.DataFrame:
    lignes = []
    for valeur in valeurs:
        local = replace(p, **{variable: valeur})
        r = simuler(local)
        eq = r.equilibre
        prod = r.produit
        entree = nickel(r.entree)
        lignes.append({
            "Paramètre": valeur,
            "Ni apparent avant équilibre (g/kg)": 1000 * nickel(r.concentre) / r.concentre.sum(),
            "Ni liquide à l’évaporation (g/kg)": (
                1000 * nickel(r.equilibre_evap.liquide) / r.equilibre_evap.liquide.sum()
                if r.equilibre_evap is not None and r.equilibre_evap.liquide.sum() else None),
            "Sursaturation S": eq.saturation if eq else None,
            f"Cristaux ({p.unite})": eq.solide.sum() if eq else None,
            "Rendement cristallisation (%)": 100 * nickel(eq.solide) / entree if eq and entree else None,
            "Apports modélisés (kWh)": r.energie[TOTAL_ENERGIE] / 3600 if r.converge else None,
            "Récupération globale du Ni (%)": r.recuperation,
            "Mg dans le recyclat (g)": 1000 * r.recycle[2] if r.converge else None,
            "Apports modélisés (kWh/kg sec)": indicateurs(local, r)["Apports modélisés (kWh/kg sec)"] if prod and r.converge else None,
        })
    return pd.DataFrame(lignes)


def courbe_solubilite(r: Resultat, p: Parametres) -> go.Figure:
    fig = go.Figure()
    for hydrate, couleur in zip((7, 6), COULEURS):
        branche = [pt for pt in points() if int(pt["hydrate"]) == hydrate]
        x = [float(pt["temperature_c"]) for pt in branche]
        y = [float(pt["solubilite"]) for pt in branche]
        fig.add_scatter(x=x, y=y, mode="lines+markers", name=f"NiSO₄·{hydrate}H₂O", line_color=couleur,
                        text=[pt["source"] for pt in branche], hovertemplate="%{x} °C · %{y}<br>%{text}<extra></extra>")
    if r.equilibre and r.equilibre.saturation is not None:
        concentration = r.equilibre.saturation * r.equilibre.csat * 100
        fig.add_scatter(x=[p.t_crist], y=[concentration], mode="markers", name="Point opératoire",
                        marker={"size": 13, "color": COULEURS[2], "symbol": "diamond"})
    fig.add_vrect(x0=31.5, x1=53.3, opacity=0.08, fillcolor=COULEURS[0], line_width=0,
                  annotation_text="Domaine α documenté")
    fig.update_layout(title="Solubilité du sulfate de nickel", xaxis_title="Température (°C)",
                      yaxis_title="NiSO₄ anhydre (g / 100 g d’eau)")
    return fig


@st.cache_data(show_spinner=False)
def carte_sensibilite(p: Parametres) -> go.Figure:
    temperatures = np.linspace(32, 53, 19)
    fractions = np.linspace(0.42, 0.75, 21)
    matrice = []
    for t in temperatures:
        ligne = []
        for f in fractions:
            r = simuler(replace(p, t_crist=float(t), evaporation=float(f)))
            ligne.append(float(r.equilibre.solide.sum()) if r.equilibre and r.converge else None)
        matrice.append(ligne)
    fig = go.Figure(go.Heatmap(x=fractions * 100, y=temperatures, z=matrice, colorscale="Teal",
                               colorbar={"title": p.unite}, hoverongaps=False))
    fig.update_layout(title="Sensibilité de la masse cristallisée", xaxis_title="Eau évaporée (%)",
                      yaxis_title="Température de cristallisation (°C)")
    return fig


def sankey(p: Parametres, r: Resultat) -> go.Figure:
    nodes = ("Alimentation fraîche", "Solution de repulpage", "Eau de lavage", "Procédé",
             "Condensat", "Séchage", "Solide sec", "Purge", "Recyclage", "Effluents de purification")
    liens = [
        (0, 3, float(r.frais.sum())),
        (1, 3, sum(float(e.solution_saturee.sum()) for e in r.etapes)),
        (2, 3, sum(e.eau_lavage for e in r.etapes)),
        (3, 4, r.eau_evaporee), (3, 5, sum(e.vapeur for e in r.etapes)),
        (3, 6, float(r.produit.seche.sum())), (3, 7, float(r.purge.sum())),
        (3, 8, float(r.recycle.sum())), (8, 3, float(r.recycle.sum())),
        (3, 9, float(r.effluents.sum())),
    ]
    source, cible, valeurs = zip(*(e for e in liens if e[2] > 0))
    fig = go.Figure(go.Sankey(node={"label": nodes, "color": ["#3C697F"] * 3 + ["#087D70"] + ["#3C697F"] * 6},
                             link={"source": source, "target": cible, "value": valeurs},
                             valuesuffix=f" {p.unite}", valueformat=".4f"))
    fig.update_layout(title="Bilan des flux de matière")
    return fig


POSTES = (
    ("Réservoir", "circle", 0, 3),
    ("Préchauffeur", "diamond", 1.5, 3),
    ("Évaporateur", "square", 3, 3),
    ("Séparateur", "triangle-up", 4.5, 3),
    ("Cristalliseur", "hexagon", 6, 3),
    ("Filtre", "diamond", 7.5, 3),
    ("Sécheur", "square", 9, 3),
    ("Cuves de repulpage", "hexagon", 10.5, 3),
    ("Condenseur", "diamond", 4.5, 4.25),
    ("Collecteur", "circle", 7.5, 1.5),
    ("Recyclage", "circle", 3, 1.5),
    ("Purge", "triangle-down", 9, 1.5),
    ("Effluents de purification", "triangle-down", 10.5, 1.5),
)


def diagramme(p: Parametres, r: Resultat) -> go.Figure:
    noms, symboles, x, y = zip(*POSTES)
    fig = go.Figure()
    for origine, destination in [*(zip(range(7), range(1, 8))), (3, 8), (5, 9), (7, 12),
                                  (9, 10), (9, 11), (10, 0)]:
        fig.add_annotation(x=x[destination], y=y[destination], ax=x[origine], ay=y[origine],
                           xref="x", yref="y", axref="x", ayref="y", text="", showarrow=True,
                           arrowsize=1, arrowwidth=1.8, arrowcolor="#8DA7B1", standoff=17, startstandoff=15)
    prod = r.produit
    valeurs = (r.frais.sum(), r.entree.sum(), r.entree.sum(), r.concentre.sum(),
               r.equilibre.solide.sum() if r.equilibre else None,
               r.etapes[0].masse_gateau if r.etapes else None,
               r.etapes[0].seche.sum() if r.etapes else None,
               prod.seche.sum() if prod else None, r.eau_evaporee,
               r.purge.sum() + r.recycle.sum() if r.purge is not None and r.converge else None,
               r.recycle.sum() if r.converge else None, r.purge.sum() if r.purge is not None and r.converge else None,
               r.effluents.sum() if r.effluents is not None and r.converge else None)
    etiquettes = [f"{nom}<br>{valeur:.4f} {p.unite}" if valeur is not None else nom
                  for nom, valeur in zip(noms, valeurs)]
    fig.add_scatter(x=x, y=y, text=etiquettes, mode="markers+text", customdata=noms,
                    textposition="bottom center", marker={"size": 28, "color": "#087D70", "symbol": symboles,
                    "line": {"width": 2, "color": "white"}}, hovertemplate="%{text}<extra></extra>")
    fig.update_layout(template="plotly_white", height=380, clickmode="event+select",
                      xaxis={"visible": False, "range": [-1, 11.6], "fixedrange": True},
                      yaxis={"visible": False, "range": [0.7, 5], "fixedrange": True},
                      margin={"l": 18, "r": 18, "t": 25, "b": 20}, font={"color": "#173947", "size": 12})
    return fig
