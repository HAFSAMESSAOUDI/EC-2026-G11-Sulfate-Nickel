from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
from Python.procede_v2 import simuler
from Python.suivi_v2 import OPERATIONS, repartition, residus, synthese
ROOT=Path(__file__).resolve().parents[2]

@pytest.mark.parametrize("taux",[0,25,40])
def test_suivi(taux):
    u,_=simuler(taux)
    assert residus(u).iloc[:,1].max()<1e-6
    t=repartition(u)
    assert abs(t["Vers PR01 (%)"]+t["Vers RJ01 (%)"]-100).max()<1e-6
    assert {k for sides in OPERATIONS.values() for side in sides for k in side}==set(u)

def test_comparer():
    t=synthese(ROOT)
    assert len(t)==14
    assert t[~t.Indicateur.str.startswith("Chauffage")]["Écart absolu"].max()<1e-6
    assert (t[t.Indicateur.str.startswith("Chauffage")]["Écart absolu"]>0).all()

def test_ateliers():
    app=AppTest.from_file(str(ROOT/"GUI"/"app.py"),default_timeout=60).run()
    app.radio(key="navigation").set_value("PFD interactif").run()
    for nom in OPERATIONS:
        app.selectbox(key="v2_atelier").set_value(nom).run()
        assert not app.exception and not app.error
        assert app.selectbox(key="v2_flux_"+nom).value in OPERATIONS[nom][0]+OPERATIONS[nom][1]
