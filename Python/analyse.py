"""Indicateurs, jeux de référence et recherche de scénarios."""

from dataclasses import asdict, replace
from hashlib import sha256
from io import BytesIO
import json

import numpy as np
import pandas as pd

from .simulation import ELEMENTS, Parametres, Resultat, nickel, simuler
from .solubilite import DATA, pression_eau

TOTAL_ENERGIE = "Total des apports modélisés"
HYPOTHESES = (
    "Équilibre binaire NiSO₄–eau, interpolation linéaire par hydrate et sans extrapolation.",
    "Les traces restent dissoutes. Les chiffres du solide prédisent le dépôt par entraînement seul.",
    "Les solutions de repulpage sont saturées en NiSO₄ et supposées sans traces.",
    "Traces comptées en sulfates (K₂SO₄ supposé, Na₂SO₄ électroneutre). Les eaux des réactifs hydratés rejoignent le solvant.",
    "Humidité = fraction de liqueur retenue. Au séchage, le sel des pores forme le même hydrate. Les traces sont comptées en sels anhydres.",
    "Lavage par mélange à l’équilibre si deplacement est faux, par déplacement idéal sans dissolution sinon. Aucune cinétique mesurée.",
    "Les eaux mères de cristallisation sont recyclées ou purgées. Les filtrats de repulpage et lessives sortent séparément.",
    "Chaleurs sensibles et latentes à coefficients constants. Recyclat supposé revenir à la température d’alimentation.",
    "Pression de saturation de l’eau pure utilisée comme repère. Élévation d’ébullition non modélisée.",
    "Les auxiliaires, les pertes thermiques et l’enthalpie de cristallisation sont exclus tant qu’ils sont inconnus.",
)


def identifiant(p: Parametres) -> str:
    cle = json.dumps(asdict(p), sort_keys=True, allow_nan=False)
    return sha256(cle.encode()).hexdigest()[:10]


def experimental() -> pd.DataFrame:
    return pd.read_csv(DATA / "choi_cristaux_2023.csv")


def essais_lavage() -> pd.DataFrame:
    """Calculs indépendants des masses publiées, comparaison après résolution."""
    lignes = []
    for deplacement in (False, True):
        for taux in (0.60, 0.65):
            p = Parametres(evaporation=taux, deplacement=deplacement)
            r = simuler(p)
            if not r.converge:
                raise ValueError("Échec du calcul de référence à 50 °C.")
            lignes.append({
                "Lavage": "Déplacement idéal" if deplacement else "Mélange à l’équilibre",
                "Évaporation (%)": 100 * taux,
                "Hydrate avant lavage (g)": 1000 * r.equilibre.solide.sum(),
                "Bruts secs (g)": 1000 * r.etapes[0].seche.sum(),
                "Produit sec final (g)": 1000 * r.produit.seche.sum(),
                "Apports modélisés (kJ/lot)": r.energie[TOTAL_ENERGIE],
                "kWh/kg sec": r.energie[TOTAL_ENERGIE] / 3600 / r.produit.seche.sum(),
                "Résidu maximal (kg)": np.max(np.abs(r.residus)),
                "Scénario": identifiant(p),
            })
    return pd.DataFrame(lignes)


def tableau_etapes(p: Parametres, r: Resultat) -> pd.DataFrame:
    return pd.DataFrame([{
        "Étape": e.nom,
        f"Cristaux hydratés ({p.unite})": e.solide.sum(),
        f"Produit sec ({p.unite})": e.seche.sum(),
        f"Ni dans le solide sec ({p.unite})": nickel(e.seche),
        f"Eau liée après séchage ({p.unite})": e.seche[1],
        f"Solution saturée ajoutée ({p.unite})": e.solution_saturee.sum(),
        f"Ni ajouté ({p.unite})": nickel(e.solution_saturee),
        f"Eau de lavage ({p.unite})": e.eau_lavage,
        f"Gâteau humide avant lavage ({p.unite})": e.masse_gateau,
        f"Hydrate dissous au lavage ({p.unite})": e.dissolution_lavage,
        f"Eau des sécheurs ({p.unite})": e.vapeur,
    } for e in r.etapes])


def taux_reduction(initial: float, final: float) -> float | None:
    return 100 * (initial - final) / initial if initial > 0 else None


def indicateurs(p: Parametres, r: Resultat) -> dict:
    produit = float(r.produit.seche.sum()) if r.produit and r.converge else None
    intensite = r.energie[TOTAL_ENERGIE] / 3600 / produit if produit else None
    return {
        "Scénario": identifiant(p), f"Solide sec ({p.unite})": produit,
        f"Hydrate avant lavage ({p.unite})": r.equilibre.solide.sum() if r.converge else None,
        "Apports modélisés (kWh/lot)" if p.laboratoire else "Apports modélisés (kW)": r.energie[TOTAL_ENERGIE] / 3600 if r.converge else None,
        "Récupération globale du Ni (%)": r.recuperation, "Apports modélisés (kWh/kg sec)": intensite,
        f"Eau évaporée ({p.unite})": r.eau_evaporee,
        f"Eau fraîche ajoutée ({p.unite})": sum(e.eau_lavage + e.solution_saturee[1] for e in r.etapes),
        f"Purge ({p.unite})": r.purge.sum() if r.purge is not None and r.converge else None,
        f"Effluents de purification ({p.unite})": r.effluents.sum() if r.effluents is not None and r.converge else None,
        f"Mg recyclé ({p.unite})": r.recycle[2] if r.converge else None,
        "Itérations": r.iterations, "Convergence": r.converge,
    }


def comparaison_nominale(p: Parametres, r: Resultat) -> pd.DataFrame:
    if not p.laboratoire:
        raise ValueError("Sélectionner une base par lot pour comparer avec la référence nominale.")
    energie_amont = r.energie["Préchauffage"] + r.energie["Évaporation"]
    secs = [float(e.seche.sum()) * 1000 for e in r.etapes]
    lignes = [
        ("Alimentation fraîche", "g/lot", p.masse * 1000, 1902.72),
        ("Eau évaporée", "g/lot", r.eau_evaporee * 1000, 930.60),
        ("Concentré total", "g/lot", r.concentre.sum() * 1000, 972.12),
        ("Cristaux bruts", "g/lot", secs[0] if secs else None, 208.4),
        ("Cristaux après 2 repulpages", "g/lot", secs[2] if len(secs) > 2 else None, 148.3),
        ("Énergie amont", "kJ/lot", energie_amont, 2618.92),
    ]
    tableau = pd.DataFrame(lignes, columns=["Grandeur", "Unité", "Python", "DWSIM / référence"])
    return ecarts(tableau)


def ecarts(tableau: pd.DataFrame) -> pd.DataFrame:
    tableau = tableau.copy()
    reference = tableau["DWSIM / référence"]
    tableau["Écart absolu"] = (tableau["Python"] - reference).abs()
    tableau["Écart relatif (%)"] = 100 * tableau["Écart absolu"] / reference.abs().replace(0, np.nan)
    return tableau


def convertir_dwsim(valeur: float, unite: str, p: Parametres) -> float:
    """Ramène les débits à la base du scénario et les puissances à la même durée."""
    heures = p.duree_h if p.laboratoire else 1.0
    facteurs = {"kg/s": 3600 * heures, "kg/h": heures, "g/s": 3.6 * heures,
                "kW": 3600 * heures, "W": 3.6 * heures, "kJ/h": heures}
    return float(valeur) * facteurs[unite]


def classe_conformite(valeur: float | None, limite: float | None, *,
                       publie: bool, limite_detection: float | None = None) -> str:
    if not publie or valeur is None or limite is None:
        return "Conformité indéterminée"
    if valeur == 0:
        if limite_detection is None or limite_detection > limite:
            return "Conformité indéterminée"
    return "Conforme" if valeur <= limite else "Non conforme"


def xlsx(feuilles: dict[str, pd.DataFrame]) -> bytes:
    tampon = BytesIO()
    with pd.ExcelWriter(tampon, engine="openpyxl") as fichier:
        for nom, cadre in feuilles.items():
            cadre.to_excel(fichier, sheet_name=nom, index=False)
            feuille = fichier.sheets[nom]
            feuille.freeze_panes = "A2"
    return tampon.getvalue()


VARIABLES = {
    "evaporation": ("Fraction d’eau évaporée", (0.45, 0.78)),
    "t_evap": ("Température d’évaporation (°C)", (40.0, 53.0)),
    "t_crist": ("Température de cristallisation (°C)", (35.0, 53.0)),
    "cycles": ("Nombre de repulpages", (0, 2)),
    "recyclage": ("Fraction recyclée", (0.0, 0.65)),
    "lavage": ("Fraction d’eau de lavage", (0.02, 0.20)),
    "chaleur_recup": ("Fraction de chaleur récupérée", (0.0, 0.45)),
}

OBJECTIFS = {
    "S1 · Réduire l’énergie": "energie",
    "S2 · Récupérer le nickel": "nickel",
    "S3 · Réduire le Mg entraîné": "mg",
    "S4 · Réduire la purge avec recyclage": "purge",
    "S5 · Compromis récupération / énergie": "compromis",
}


def optimiser(base: Parametres, bornes: dict, objectifs: list[str],
              minimum_ni: float, minimum_purge: float, maximum_energie: float,
              maximum_mg: float | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    from scipy.optimize import differential_evolution

    noms = list(bornes)
    admissibles = {}
    candidats = []
    ref = simuler(base)
    ref_produit = ref.produit
    ref_ind = indicateurs(base, ref)
    ref_intensite = ref_ind["Apports modélisés (kWh/kg sec)"] or 1.0
    candidats.append({
        "Cas": "S0 · Cas actif", "Statut": "Référence de comparaison", **ref_ind,
        "Variation énergie (kWh/kg sec)": 0.0 if ref_produit and ref_produit.seche.sum() else None,
        "Variation récupération (points)": 0.0 if ref.recuperation is not None else None,
    })

    def evaluer(x, cible):
        modifs = {n: int(v) if n == "cycles" else float(v) for n, v in zip(noms, x)}
        if "t_evap" in modifs:
            pression = pression_eau(modifs["t_evap"])
            if pression is None:
                return 1e6
            modifs["pression"] = pression
        p = replace(base, **modifs)
        if not 31.5 <= p.t_crist <= 53.3 or 1 - p.recyclage < minimum_purge:
            return 1e6
        pression_sat = pression_eau(p.t_evap)
        if pression_sat is None or abs(p.pression - pression_sat) > 0.05 * pression_sat:
            return 1e6
        try:
            r = simuler(p)
        except ValueError:
            return 1e6
        if not r.converge or r.produit is None or not r.produit.seche.sum() or r.recuperation is None:
            return 1e6
        production = float(r.produit.seche.sum())
        intensite = r.energie[TOTAL_ENERGIE] / 3600 / production
        mg = float(r.produit.seche[2]) / production * 1e6
        if maximum_mg is not None and mg > maximum_mg:
            return 1e6 + mg - maximum_mg
        if r.recuperation < minimum_ni or intensite > maximum_energie:
            return 1e6 + max(0, minimum_ni - r.recuperation) + max(0, intensite - maximum_energie)
        ligne = {**indicateurs(p, r), "Mg entraîné (mg/kg sec)": mg,
                 "Variation énergie (kWh/kg sec)": intensite - ref_intensite,
                 "Variation récupération (points)": r.recuperation - ref.recuperation if ref.recuperation is not None else None,
                 "Pression (mbar)": p.pression, **{n: getattr(p, n) for n in noms}}
        admissibles[ligne["Scénario"]] = ligne
        scores = {"energie": intensite, "nickel": -r.recuperation,
                  "mg": mg, "purge": float(r.purge.sum()) / p.masse,
                  "compromis": intensite / ref_intensite - r.recuperation / 100}
        if cible == "purge" and p.recyclage <= 0:
            return 1e6
        return scores[cible]

    for objectif in objectifs:
        cible = OBJECTIFS[objectif]
        optimum = differential_evolution(
            evaluer, list(bornes.values()), args=(cible,), rng=11,
            maxiter=10, popsize=5, polish=False, integrality=[n == "cycles" for n in noms],
        )
        if optimum.fun >= 1e6:
            candidats.append({"Cas": objectif, "Statut": "Aucune solution admissible trouvée"})
            continue
        modifs = {n: int(v) if n == "cycles" else float(v) for n, v in zip(noms, optimum.x)}
        if "t_evap" in modifs:
            modifs["pression"] = pression_eau(modifs["t_evap"])
        ligne = admissibles[identifiant(replace(base, **modifs))]
        statut = "Recherche convergée" if optimum.success else "Meilleur candidat dans le budget d’itérations"
        candidats.append({"Cas": objectif, "Statut": statut, **ligne})
    return pd.DataFrame(candidats), pd.DataFrame(admissibles.values())
