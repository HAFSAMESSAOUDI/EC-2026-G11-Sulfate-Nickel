"""Solubilité binaire par domaine historique de stabilité."""

import csv
from functools import lru_cache
from math import isfinite
from pathlib import Path

import numpy as np

DATA = Path(__file__).with_name("data")
M_NI = 58.6934
M_SEL = 154.75
M_EAU = 18.01528
NI_DANS_SEL = M_NI / M_SEL


class HorsDomaine(ValueError):
    """Un calcul de saturation manque de données sur le domaine demandé."""


@lru_cache
def points() -> tuple[dict, ...]:
    with (DATA / "solubilite.csv").open(encoding="utf-8", newline="") as fichier:
        return tuple(csv.DictReader(fichier))


def solubilite(temperature: float) -> tuple[float, int]:
    """Retourne kg NiSO₄ anhydre / kg d'eau libre, et le nombre d'eaux liées."""
    if not isfinite(temperature) or not 0 <= temperature <= 84.8:
        raise HorsDomaine("Solubilité indisponible hors de 0 à 84,8 °C.")
    # Limite révisée (Manomenova et al., § II.1). Aucun point sûr entre
    # le dernier heptahydrate et le premier hexahydrate de Gmelin.
    hydrate = 7 if temperature < 31.5 else 6
    branche = [point for point in points() if int(point["hydrate"]) == hydrate]
    abscisses = [float(point["temperature_c"]) for point in branche]
    if not abscisses[0] <= temperature <= abscisses[-1]:
        raise HorsDomaine("Solubilité indisponible entre 30 et 35 °C près de la transition d’hydrate.")
    ordonnees = [float(point["solubilite"]) / 100 for point in branche]
    return float(np.interp(temperature, abscisses, ordonnees)), hydrate


def pression_eau(temperature: float) -> float | None:
    """Pression de vapeur de l'eau pure en mbar (Antoine NIST, 304–333 K)."""
    kelvin = temperature + 273.15
    if 304 <= kelvin <= 333:
        return 1000 * 10 ** (5.20389 - 1733.926 / (kelvin - 39.485))
    return None
