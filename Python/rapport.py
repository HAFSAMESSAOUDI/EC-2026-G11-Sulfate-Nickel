"""Reproduit les exports nominaux et les figures pour Sphinx."""

from dataclasses import replace
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .analyse import OBJECTIFS, TOTAL_ENERGIE, comparaison_nominale, essais_lavage, experimental, indicateurs, optimiser
from .simulation import NOMS_COMPOSANTS, Parametres, simuler

RACINE = Path(__file__).resolve().parent.parent


def generer() -> None:
    resultats = RACINE / "Resultats"
    images = resultats / "figures"
    images.mkdir(parents=True, exist_ok=True)
    base = Parametres()
    actif = simuler(base)
    essais_lavage().to_csv(resultats / "essais-60-65.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame({"Composant": NOMS_COMPOSANTS, "Résidu (kg/lot)": actif.residus}).to_csv(
        resultats / "bilans.csv", index=False, encoding="utf-8-sig")
    comparaison_nominale(base, actif).to_csv(resultats / "comparaison.csv", index=False, encoding="utf-8-sig")
    variantes = {"Nominal": base, "Évaporation +5 points": replace(base, evaporation=0.65),
                 "Cristallisation à 45 °C": replace(base, t_crist=45), "Recyclage à 30 %": replace(base, recyclage=0.3)}
    pd.DataFrame([{"Nom": nom, **indicateurs(p, simuler(p))} for nom, p in variantes.items()]).to_csv(
        resultats / "scenarios.csv", index=False, encoding="utf-8-sig")
    optimiser(base, {"evaporation": (0.48, 0.73), "t_crist": (35, 53), "recyclage": (0, 0.65)},
              list(OBJECTIFS), 5, 0.10, 30)[0].to_csv(resultats / "optimisation.csv", index=False, encoding="utf-8-sig")

    from .diagnostic import diagnostic, etude
    for fichier, tableau in zip(("sensibilite", "reconciliation"), etude().values()):
        tableau.to_csv(resultats / (fichier + ".csv"), index=False, encoding="utf-8-sig")
    for fichier, tableau in zip(("essais-physiques", "bornes-nickel", "controles-60"), diagnostic().values()):
        tableau.to_csv(resultats / (fichier + ".csv"), index=False, encoding="utf-8-sig")
    experience = experimental().dropna(subset=["cristaux_g"])
    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    for nom in ("Mg", "Cu", "Zn", "Ca"):
        ax.plot(experience["etape"], experience[nom], marker="o", label=nom)
    ax.set(title="Impuretés avant et après repulpage — Choi et Azimi (2023)", ylabel="Teneur (mg/kg de solide sec)")
    ax.legend()
    ax.grid(alpha=0.25)
    fig.savefig(images / "impuretes-experimentales.png", dpi=160)
    fig.savefig(RACINE / "docs" / "_static" / "g11-impuretes-experimentales.png", dpi=160)
    plt.close(fig)

    evaporation = np.linspace(0.35, 0.74, 36)
    energie = [simuler(replace(base, evaporation=float(x))).energie[TOTAL_ENERGIE] / 3600 for x in evaporation]
    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    ax.plot(evaporation * 100, energie, color="#087D70")
    ax.set(title="Apports énergétiques selon le taux d’évaporation",
           xlabel="Eau libre évaporée (%)", ylabel="Apports modélisés (kWh/lot)")
    ax.grid(alpha=0.25)
    fig.savefig(images / "energie-evaporation.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    generer()
