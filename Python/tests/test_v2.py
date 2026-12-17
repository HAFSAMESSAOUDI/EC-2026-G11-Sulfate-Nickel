from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from Python.procede_v2 import simuler, NOMS, ppm
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[2]

@pytest.mark.parametrize("retour", [0,25])
def test_bilan_dwsim(retour):
    u,m=simuler(retour)
    df=pd.read_csv(ROOT/"Resultats"/"V2"/f"R{retour:02}.csv").set_index("flux")
    assert set(u)==set(df.dropna(subset=["g_h"]).index)
    for k,v in u.items():
        np.testing.assert_allclose(v,df.loc[k,NOMS].values*df.loc[k,"g_h"],atol=1e-7,rtol=0)
    assert m["Résidu (g/h)"]<1e-6
    assert ppm(u["PR01"])[0]<1

def test_sensibilite():
    assert ppm(simuler(25,0)[0]["PR01"])[0]>100
    with pytest.raises(ValueError):
        simuler(0,99.5,55)

def test_v2():
    a=AppTest.from_file(str(ROOT/"GUI"/"app.py"),default_timeout=60).run()
    assert not a.exception and "125,81" in a.metric[0].value
    choix=a.selectbox(key="cas_v2").options
    a.selectbox(key="cas_v2").set_value(choix[1]).run()
    assert "29,06" in a.metric[0].value
    for page in a.radio(key="navigation").options:
        a.radio(key="navigation").set_value(page).run()
        assert not a.exception and not a.error
    a.selectbox(key="cas_v2").set_value(choix[2]).run()
    a.sidebar.slider[1].set_value(95.)
    a.sidebar.button[0].click().run()
    assert not a.exception and a.session_state["v2_params"][1]==95.
