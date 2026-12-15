from pathlib import Path
from parametres import M_NI, M_SEL, NI_G_KG, CP, LATENTE
import csv
from math import isfinite

ROOT = Path(__file__).resolve().parents[1]
F = 133.4 / (NI_G_KG / 1000)
W = F - 133.4 * M_SEL / M_NI

def energie(evap=60, recuperation=0):
    """Retourne eau évaporée (g), chaleur brute et externe (kJ/lot)."""
    if not (50 <= evap <= 65 and 0 <= recuperation <= 30):
        raise ValueError("Évaporation de 50 à 65 % et récupération de 0 à 30 %.")
    v = W * evap / 100
    sensible = F / 1000 * CP * 25
    latent = v / 1000 * LATENTE
    return v, sensible + latent, sensible + latent * (1 - recuperation / 100)

def bilan():
    v = energie()[0]
    m = F - v
    flux = {"Solution NiSO4": F, "50 C": F, "Diphasique": F,
            "Vapeur H2O": v, "Condensat": v, "Concentre": m,
            "Retour a 1 atm": m, "Suspension": m}
    entrees, sorties = F, v
    for i, sec in enumerate((208.4, 179.9, 148.3)):
        if i:
            ajout = m * 0.85 / 0.15
            entrees += ajout
            m += ajout
            flux[f"NiSO4 sature {i}"] = ajout
            flux[f"Pulpe {i}"] = m
        gateau = sec / 0.95
        eau = gateau * 0.1
        filtrat = m + eau - gateau
        entrees += eau
        sorties += filtrat + gateau - sec
        n = i + 1
        flux[f"Eau DI {n}"] = eau
        flux[f"Vers filtre {n}"] = m + eau
        flux["Eaux meres" if not i else f"Filtrat {i}"] = filtrat
        flux[f"Gateau {n}"] = gateau
        flux[f"Humidite {n}"] = gateau - sec
        flux[f"Cristaux {sec} g" if i < 2 else "NiSO4.6H2O | 148.3 g"] = sec
        m = sec
    if abs(entrees - sorties - m) > 1e-6 or not all(isfinite(x) and x > 0 for x in flux.values()):
        raise ArithmeticError("Bilan incohérent")
    return flux

def export():
    res = ROOT / "Resultats"
    res.mkdir(exist_ok=True)
    with (ROOT / "DWSIM/flux.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.reader(f, delimiter=";"))[1:]
    ref = {k:float(v.replace(",", ".")) for k,v in rows}
    py = bilan()
    if len(ref) != 30 or ref.keys() != py.keys():
        raise ValueError("Les 30 noms de courants doivent correspondre.")
    with (res / "comparaison.csv").open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["Courant","DWSIM (g)","Python (g)","Écart absolu (g)"])
        for k,v in ref.items():
            w.writerow([k,f"{v:.3f}",f"{py[k]:.3f}",f"{abs(v-py[k]):.2e}"])
    with (res / "scenarios.csv").open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["Évap. (%)","Récup. (%)","Vapeur (g)","Brut (kJ)","Externe (kJ)"])
        for e,r in [(50,0),(55,0),(60,0),(60,10),(60,20),(60,30),(65,0)]:
            w.writerow([e,r,*[f"{x:.2f}" for x in energie(e,r)]])
    print("Écart maximal (g)",max(abs(ref[k]-v) for k,v in py.items()))

if __name__ == "__main__":
    export()
