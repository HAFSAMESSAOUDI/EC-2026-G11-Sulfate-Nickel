"""Inspection des flux V2. Les masses sont en grammes par heure."""
import numpy as np
import pandas as pd
from Python.procede_v2 import ENTREES, SORTIES, METAL, M, TRACES, nickel, simuler, equivalent

OPERATIONS = {
    "IX100 · Polissage": (["F01"], ["A01", "J01"]),
    "E101 · Préchauffage": (["A01"], ["F02"]),
    "EV101 · Évaporation": (["F02", "R02"], ["M01", "W01"]),
    "E103 · Vaporisation": (["W01"], ["V01"]),
    "E102 · Condensation": (["V01"], ["D01"]),
    "CR101 · Cristallisation": (["M01"], ["C01", "L01"]),
    "SP101 · Partage": (["L01"], ["P01", "R01"]),
    "RC101 · Recyclage": (["R01"], ["R02"]),
}
for j in (1, 2, 3):
    if j > 1:
        OPERATIONS[f"RP10{j-1} · Repulpage {j-1}"] = ([f"C1{j-1}", f"Sa{j}"], [f"B0{j}"])
    OPERATIONS[f"Lavage {j}"] = (["C01" if j == 1 else f"B0{j}", f"W1{j}"], [f"S0{j}"])
    OPERATIONS[f"F10{j} · Filtration"] = ([f"S0{j}"], [f"G0{j}", f"L1{j}"])
    OPERATIONS[f"D10{j} · Séchage"] = ([f"G0{j}"], [f"C1{j}", f"H0{j}"])
OPERATIONS["HY101 · Hydrate"] = (["C13"], ["PR01"])
OPERATIONS["MX201 · Collecte"] = (["J01","P01","L11","L12","L13"], ["RJ01"])


def residus(u):
    rows = []
    for nom, (amont, aval) in OPERATIONS.items():
        diff = sum(equivalent(u[k]) for k in amont) - sum(equivalent(u[k]) for k in aval)
        rows.append({"Opération": nom, "Résidu maximal (g/h)": max(abs(diff))})
    return pd.DataFrame(rows)


def repartition(u):
    def elements(v):
        return np.r_[nickel(v), v[2:8]*METAL[1:]/M[2:8]]
    total = elements(sum(u[k] for k in ENTREES))
    produit, rejet = elements(u["PR01"]), elements(u["RJ01"])
    reste = elements(sum(u[k] for k in SORTIES if k not in ("PR01","RJ01")))
    return pd.DataFrame({"Élément": ["Ni", *TRACES], "Entrées (g/h)": total,
        "PR01 (g/h)": produit, "RJ01 (g/h)": rejet, "Autres sorties (g/h)": reste,
        "Vers PR01 (%)": 100*produit/total, "Vers RJ01 (%)": 100*rejet/total})


def energie(u):
    return (u["A01"].sum()*3.8*25 + u["W01"].sum()*2382)/1000


def synthese(root):
    rows = []
    for taux in (0, 25):
        cas = f"R{taux:02d}"
        u, m = simuler(taux)
        ref = pd.read_csv(root/"Resultats"/"V2"/(cas+".csv")).set_index("flux")
        def ni(k):
            return ref.at[k,"g_h"]*METAL[0]*(ref.at[k,"NiSO4"]/M[1]+ref.at[k,"Hydrate"]/M[8])
        for k, a, b in [
            ("Retour R02 (g/h)",u["R02"].sum(),ref.at["R02","g_h"]),
            ("Sa2 + Sa3 (g/h)",sum(u[j].sum() for j in ("Sa2","Sa3")),ref.loc[["Sa2","Sa3"],"g_h"].sum()),
            ("Produit PR01 (g/h)",m["Produit (g/h)"],ref.at["PR01","g_h"]),
            ("Hydrate (%)",m["Hydrate (%)"],100*ref.at["PR01","Hydrate"]),
            ("Ni récupéré (%)",m["Ni récupéré (%)"],100*ni("PR01")/sum(ni(j) for j in ENTREES)),
            ("Rejets RJ01 (g/h)",m["Rejets (g/h)"],ref.at["RJ01","g_h"]),
            ("Chauffage (kJ/h)",energie(u),3600*ref.loc[["Q-PH","QV"],"kW"].sum())]:
            rows.append({"Cas":cas,"Indicateur":k,"Python":a,"DWSIM":b,
                         "Écart absolu":abs(a-b),"Écart relatif (%)":100*abs(a-b)/abs(b) if b else None})
    return pd.DataFrame(rows)
