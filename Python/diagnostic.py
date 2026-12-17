"""Étude fixe du lot Choi à 50 °C, sans ajustement sur les solides."""
from dataclasses import replace

import pandas as pd

from .analyse import TOTAL_ENERGIE, experimental
from .simulation import Parametres, alimentation, simuler, nickel
from .solubilite import DATA


def fraction(p, cible):
    def bilan(f):
        flux = simuler(replace(p, evaporation=0.60, part_deplacement=f)).etapes[0].lessive
        return 1000 * nickel(flux) - cible * flux.sum()

    a, b = bilan(0), bilan(1)
    if a * b > 0 or a == b:
        raise ValueError("Le lavage mesuré ne permet pas de déterminer la fraction.")
    return float(a / (a - b))


def diagnostic():
    phases = pd.read_csv(DATA / "choi_phases.csv")
    base = Parametres()
    frais = alimentation(base)
    ni = 1000 * nickel(frais)
    bornes, essais, controles = [], [], []
    for taux, c in zip((25, 50, 60), phases.Ni.iloc[:3]):
        plafond = ni / (base.masse - taux / 100 * frais[1])
        bornes.append({"Taux (%)": taux, "Ni mesuré (g/kg)": c, "Plafond (g/kg)": plafond,
                       "Excès (g/kg)": c - plafond, "Évaporation minimale (%)": 100*(base.masse-ni/c)/frais[1]})
    lavage = phases.iloc[5]
    solides = experimental().dropna(subset=["cristaux_g"])
    for ion in (False, True):
        p = replace(base, ion_commun=ion)
        part = fraction(p, lavage.Ni)
        for f in (0, part):
            nom = ("Ion commun idéal" if ion else "Binaire") + (" / partiel" if f else " / mélange")
            for taux in (60, 65):
                r = simuler(replace(p, evaporation=taux/100, part_deplacement=f))
                if not r.converge:
                    raise ValueError(r.avis)
                brut = r.etapes[0]
                flux = brut.lessive
                final = 1000*r.produit.seche.sum()
                essais.append({"Modèle": nom, "Taux (%)": taux, "Final (g)": final,
                               "Apports (kJ)": r.energie[TOTAL_ENERGIE],
                               "Écart final (%)": 100*(final/solides.cristaux_g.iloc[-1]-1) if taux==60 else None,
                               "Brut sec (g)": 1000*brut.seche.sum(), "Déplacement initial (%)": 100*f,
                               "Ni lavage (g/kg)": 1000*nickel(flux)/flux.sum(),
                               "Dissolution initiale (g)": 1000*brut.dissolution_lavage,
                               "Résidu max (kg)": max(abs(r.residus))})
                if taux == 60:
                    def comparer(variable, calcul, mesure):
                        controles.append({"Modèle": nom, "Contrôle": variable, "Calcul": calcul,
                                          "Mesure": mesure, "Écart (%)": 100*(calcul/mesure-1)})
                    comparer("Mg lavage (g/kg)", 1000*flux[2]/flux.sum(), lavage.Mg)
                    comparer("Ni eaux mères (g/kg)", 1000*nickel(brut.liquide)/brut.liquide.sum(), phases.Ni.iloc[4])
                    for e, ref in zip(r.etapes, solides.itertuples()):
                        comparer(e.nom+" (g)", 1000*e.seche.sum(), ref.cristaux_g)
                        comparer(e.nom+" Mg (mg/kg)", 1e6*e.seche[2]/e.seche.sum(), ref.Mg)
    return {"Essais physiques": pd.DataFrame(essais), "Bornes Ni": pd.DataFrame(bornes),
            "Contrôles à 60": pd.DataFrame(controles)}


def etude():
    """Calcul nominal et perturbations individuelles, sans optimisation."""
    import numpy as np
    phases = pd.read_csv(DATA / "choi_phases.csv")
    colonnes = ["Ni", "Mg", "Zn"]
    c = phases[colonnes].to_numpy(float)
    p = Parametres(ion_commun=True)
    frais = alimentation(p)
    charge = p.masse*np.array([p.nickel, *p.traces[:2]])
    bilans = []
    for i in (2, 3, 4):
        matrice = np.stack([c[i], c[i+4]], axis=1)/charge[:, None]
        for indices in ([0,1,2], [0,1], [0,2]):
            x = np.linalg.lstsq(matrice[indices], np.ones(len(indices)), rcond=None)[0]
            erreurs = 100*(matrice@x-1)
            bilans.append({"Phase": phases.etape.iloc[i], "Bilans": "+".join(colonnes[j] for j in indices),
                           "Admissible": bool(min(x)>=0), "Liquide (g)": 1000*x[0], "Solide (g)": 1000*x[1],
                           "Perte équiv. (%)": 100*(p.masse-x.sum())/frais[1],
                           **{k+" résidu (%)":v for k,v in zip(colonnes, erreurs)}})
    d = tuple(c[6,1:]*c[2,0]/(c[2,1:]*c[6,0]))
    p = replace(p, partage_mg_zn=d)
    p = replace(p, part_deplacement=fraction(p, phases.Ni.iloc[5]))
    lignes = []
    essais = {"Nominal": {}, "Sans partage": {"partage_mg_zn":(0.,0.)},
              "Sans ion commun": {"ion_commun":False},
              "Maturation · perte 1 % eau restante":{"perte_maturation":.01},
              "Maturation · perte 2 % eau restante":{"perte_maturation":.02},
              "Solubilité −1 %":{"facteur_solubilite":.99}, "Solubilité +1 %":{"facteur_solubilite":1.01},
              "Humidité 4 %":{"humidite":.04}, "Humidité 6 %":{"humidite":.06},
              "Ni initial −1 %":{"nickel":.99*p.nickel}, "Ni initial +1 %":{"nickel":1.01*p.nickel}}
    ref = experimental().iloc[-1].cristaux_g
    for taux in (60,65):
        for label, params in essais.items():
            q = replace(p, evaporation=taux/100, **params)
            r = simuler(q)
            if not r.converge:
                raise ValueError(r.avis)
            brut = r.etapes[0].seche
            m = 1000*r.produit.seche.sum()
            if label == "Nominal":
                m0 = m
            lignes.append({"Taux (%)":taux, "Hypothèse":label, "Final (g)":m,
                           "Variation (g)":m-m0, "Apports (kJ)":r.energie[TOTAL_ENERGIE],
                           "Écart (%)":100*(m/ref-1) if taux==60 else None,
                           "Brut sec (g)":1000*brut.sum(), "Mg brut (mg/kg)":1e6*brut[2]/brut.sum(),
                           "Zn brut (mg/kg)":1e6*brut[3]/brut.sum(),
                           "D Mg":q.partage_mg_zn[0], "D Zn":q.partage_mg_zn[1],
                           "Eau maturation (g)":1000*frais[1]*(1-q.evaporation)*q.perte_maturation,
                           "Résidu max (kg)":max(abs(r.residus))})
    return {"Sensibilité":pd.DataFrame(lignes), "Réconciliation":pd.DataFrame(bilans)}
