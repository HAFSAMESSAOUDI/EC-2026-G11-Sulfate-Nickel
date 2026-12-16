"""Contrôle indépendant des exports DWSIM. Python 3.11+, bibliothèque standard."""
from pathlib import Path
import csv

for cas in ("R00", "R25"):
    with Path(__file__).with_name(cas + ".csv").open(encoding="utf-8") as f:
        rows = {r["flux"]: r for r in csv.DictReader(f)}
    def mass(tag, component):
        row = rows[tag]
        return float(row["g_h"]) * float(row[component])
    def total(tags, component):
        return sum(mass(k, component) for k in tags.split())
    inputs = "F01 W11 W12 W13 Sa2 Sa3"
    outputs = "D01 H01 H02 H03 PR01 RJ01"
    hydrate = mass("PR01", "Hydrate")
    errors = []
    for c in "Water NiSO4 MgSO4 ZnSO4 CuSO4 CaSO4 K2SO4 Na2SO4".split():
        bound = {"Water": 6*18.01528, "NiSO4": 154.75}.get(c, 0) / 262.84168
        errors.append(abs(total(inputs, c)-total(outputs, c)-bound*hydrate))
        errors.append(abs(total("J01 P01 L11 L12 L13", c)-mass("RJ01", c)))
    if max(errors) > 1e-6:
        raise ValueError((cas, max(errors)))
    ni_in = total(inputs, "NiSO4") * 58.6934/154.75
    ni_out = hydrate * 58.6934/262.84168 + mass("PR01", "NiSO4") * 58.6934/154.75
    heat = sum(float(rows[k]["kW"]) for k in ("Q-PH","QV")) * 3600
    print(cas, "erreur max (g/h)", max(errors), "Ni entrant et produit (g/h)", ni_in, ni_out,
          "récupération Ni (%)", 100*ni_out/ni_in, "chauffage (kJ/h)", heat)
