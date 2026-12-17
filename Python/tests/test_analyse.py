from dataclasses import replace
from io import BytesIO

import pandas as pd
import pytest

from Python.analyse import (
    classe_conformite, convertir_dwsim, ecarts, experimental, optimiser, taux_reduction, xlsx,
)
from Python.simulation import Parametres


def test_reference_et_limites_client():
    data = experimental()
    assert data["cristaux_g"].dropna().tolist() == [208.4, 179.9, 148.3]
    assert data.iloc[-1]["Mg"] == 190
    assert data["ni_solution_ajoutee_g"].sum() == pytest.approx(268.6)
    assert taux_reduction(60, 80) == pytest.approx(-100 / 3)
    assert taux_reduction(0, 0) is None
    assert classe_conformite(190, 250, publie=True) == "Conforme"
    assert classe_conformite(190, 100, publie=True) == "Non conforme"
    assert classe_conformite(190, 250, publie=False) == "Conformité indéterminée"
    assert classe_conformite(0, 50, publie=True) == "Conformité indéterminée"
    assert classe_conformite(0, 50, publie=True, limite_detection=10) == "Conforme"


def test_unites_ecarts_et_excel():
    p = Parametres(duree_h=2)
    assert convertir_dwsim(1, "kg/s", p) == 7200
    assert convertir_dwsim(1, "kW", replace(p, laboratoire=False)) == 3600
    table = ecarts(pd.DataFrame({"Python": [2397.45, 5], "DWSIM / référence": [2618.92, 0]}))
    assert table.iloc[0]["Écart relatif (%)"] == pytest.approx(8.4565, rel=1e-4)
    assert pd.isna(table.iloc[1]["Écart relatif (%)"])
    export = xlsx({"Comparaison": table})
    pd.testing.assert_frame_equal(pd.read_excel(BytesIO(export)), table)


def test_optimisation_avec_cycles_entiers_et_contrainte_impossible():
    objectif = "S2 · Récupérer le nickel"
    bornes = {"evaporation": (0.58, 0.7), "cycles": (0, 2)}
    lignes, variantes = optimiser(Parametres(), bornes, [objectif], 5, 0.1, 30)
    assert lignes.iloc[-1]["Cas"] == objectif
    assert not variantes.empty
    assert all(variantes["cycles"].isin([0, 1, 2]))
    impossible, _ = optimiser(Parametres(), bornes, [objectif], 0, 0.1, 0.001)
    assert impossible.iloc[-1]["Statut"] == "Aucune solution admissible trouvée"
